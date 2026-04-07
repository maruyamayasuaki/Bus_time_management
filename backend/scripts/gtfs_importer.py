"""
GTFS-JP データインポートスクリプト

使い方:
  python scripts/gtfs_importer.py --operator kyoto_city --gtfs-zip /path/to/gtfs.zip
  python scripts/gtfs_importer.py --all   # 設定済み全社を取得・インポート

注意:
  本スクリプトを実行する前に、公共交通オープンデータセンター (ODPT) または各社の
  公式GTFSリリースページからGTFS-JPのZIPファイルを取得してください。
  実際のダウンロードURLは config.py の GTFS_SOURCES を参照してください。
"""

import argparse
import csv
import io
import sys
import zipfile
import datetime
import unicodedata
from pathlib import Path

# backend/ ルートを sys.path に追加
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.database import SessionLocal, Base, engine
from app.models import Operator, Stop, Route, Trip, StopTime, Calendar, CalendarDate
from app.core.config import settings


def normalize_stop_name(name: str) -> str:
    """停留所名を正規化（全角→半角、スペース除去、表記ゆれを吸収）"""
    name = unicodedata.normalize("NFKC", name)
    name = name.replace("　", "").replace(" ", "")
    return name


def read_csv_from_zip(zf: zipfile.ZipFile, filename: str) -> list[dict]:
    """ZIPファイル内のCSVを読み込む"""
    try:
        with zf.open(filename) as f:
            content = f.read().decode("utf-8-sig")
            reader = csv.DictReader(io.StringIO(content))
            return list(reader)
    except KeyError:
        print(f"  [WARN] {filename} not found in zip, skipping.")
        return []


def import_gtfs(operator_key: str, gtfs_zip_path: str) -> None:
    """GTFSデータをデータベースにインポートする"""
    print(f"=== Importing GTFS for operator: {operator_key} ===")
    print(f"  Source: {gtfs_zip_path}")

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # オペレーター情報の登録
        operator = db.query(Operator).filter_by(operator_key=operator_key).first()
        if not operator:
            operator = Operator(
                operator_key=operator_key,
                name=_operator_display_name(operator_key),
                gtfs_source_url=settings.GTFS_SOURCES.get(operator_key),
            )
            db.add(operator)
            db.flush()
        else:
            print(f"  Operator already exists (id={operator.id}), updating data...")
            # 既存データを削除して再インポート
            _delete_operator_data(db, operator.id)

        with zipfile.ZipFile(gtfs_zip_path) as zf:
            # ---- stops.txt ----
            print("  Importing stops...")
            stops_map: dict[str, Stop] = {}
            for row in read_csv_from_zip(zf, "stops.txt"):
                stop_id = row.get("stop_id", "").strip()
                stop_name = row.get("stop_name", "").strip()
                if not stop_id or not stop_name:
                    continue
                stop = Stop(
                    operator_id=operator.id,
                    stop_id=stop_id,
                    stop_name=stop_name,
                    normalized_name=normalize_stop_name(stop_name),
                    stop_lat=float(row["stop_lat"]) if row.get("stop_lat") else None,
                    stop_lon=float(row["stop_lon"]) if row.get("stop_lon") else None,
                )
                db.add(stop)
                stops_map[stop_id] = stop
            db.flush()

            # ---- routes.txt ----
            print("  Importing routes...")
            routes_map: dict[str, Route] = {}
            for row in read_csv_from_zip(zf, "routes.txt"):
                route_id = row.get("route_id", "").strip()
                if not route_id:
                    continue
                route = Route(
                    operator_id=operator.id,
                    route_id=route_id,
                    route_short_name=row.get("route_short_name", "").strip() or None,
                    route_long_name=row.get("route_long_name", "").strip() or None,
                )
                db.add(route)
                routes_map[route_id] = route
            db.flush()

            # ---- trips.txt ----
            print("  Importing trips...")
            trips_map: dict[str, Trip] = {}
            for row in read_csv_from_zip(zf, "trips.txt"):
                route_id = row.get("route_id", "").strip()
                trip_id = row.get("trip_id", "").strip()
                service_id = row.get("service_id", "").strip()
                if not trip_id or route_id not in routes_map:
                    continue
                trip = Trip(
                    operator_id=operator.id,
                    route_id=routes_map[route_id].id,
                    trip_id=trip_id,
                    service_id=service_id,
                    trip_headsign=row.get("trip_headsign", "").strip() or None,
                    direction_id=int(row["direction_id"]) if row.get("direction_id") else None,
                )
                db.add(trip)
                trips_map[trip_id] = trip
            db.flush()

            # ---- stop_times.txt ----
            print("  Importing stop_times (this may take a while)...")
            batch = []
            for row in read_csv_from_zip(zf, "stop_times.txt"):
                trip_id = row.get("trip_id", "").strip()
                stop_id = row.get("stop_id", "").strip()
                departure_time = row.get("departure_time", "").strip()
                if trip_id not in trips_map or stop_id not in stops_map or not departure_time:
                    continue
                batch.append(
                    StopTime(
                        trip_id=trips_map[trip_id].id,
                        stop_id=stops_map[stop_id].id,
                        arrival_time=row.get("arrival_time", "").strip() or None,
                        departure_time=departure_time,
                        stop_sequence=int(row.get("stop_sequence", 0)),
                    )
                )
                if len(batch) >= 1000:
                    db.add_all(batch)
                    db.flush()
                    batch = []
            if batch:
                db.add_all(batch)
                db.flush()

            # ---- calendar.txt ----
            print("  Importing calendar...")
            for row in read_csv_from_zip(zf, "calendar.txt"):
                service_id = row.get("service_id", "").strip()
                if not service_id:
                    continue
                db.add(
                    Calendar(
                        operator_id=operator.id,
                        service_id=service_id,
                        monday=row.get("monday") == "1",
                        tuesday=row.get("tuesday") == "1",
                        wednesday=row.get("wednesday") == "1",
                        thursday=row.get("thursday") == "1",
                        friday=row.get("friday") == "1",
                        saturday=row.get("saturday") == "1",
                        sunday=row.get("sunday") == "1",
                        start_date=datetime.date.fromisoformat(row["start_date"]),
                        end_date=datetime.date.fromisoformat(row["end_date"]),
                    )
                )

            # ---- calendar_dates.txt ----
            print("  Importing calendar_dates...")
            for row in read_csv_from_zip(zf, "calendar_dates.txt"):
                service_id = row.get("service_id", "").strip()
                if not service_id:
                    continue
                db.add(
                    CalendarDate(
                        operator_id=operator.id,
                        service_id=service_id,
                        date=datetime.date.fromisoformat(row["date"]),
                        exception_type=int(row.get("exception_type", 1)),
                    )
                )

        operator.last_updated = datetime.datetime.utcnow()
        db.commit()
        print(f"  Done! Operator '{operator.name}' imported successfully.")

    except Exception as e:
        db.rollback()
        print(f"  [ERROR] Import failed: {e}")
        raise
    finally:
        db.close()


def _operator_display_name(key: str) -> str:
    names = {
        "kyoto_city": "京都市バス",
        "kyoto_bus": "京都バス",
        "keihan_kyoto": "京阪京都交通",
        "yasaka": "ヤサカバス",
    }
    return names.get(key, key)


def _delete_operator_data(db, operator_id: int) -> None:
    """既存のオペレーターデータを削除（再インポート用）"""
    from sqlalchemy import delete
    db.execute(delete(Calendar).where(Calendar.operator_id == operator_id))
    db.execute(delete(CalendarDate).where(CalendarDate.operator_id == operator_id))
    # StopTime は Trip → Stop を介して削除
    trip_ids = [t.id for t in db.query(Trip).filter_by(operator_id=operator_id).all()]
    if trip_ids:
        db.execute(delete(StopTime).where(StopTime.trip_id.in_(trip_ids)))
    db.execute(delete(Trip).where(Trip.operator_id == operator_id))
    db.execute(delete(Route).where(Route.operator_id == operator_id))
    db.execute(delete(Stop).where(Stop.operator_id == operator_id))
    db.flush()


def main():
    parser = argparse.ArgumentParser(description="GTFSデータをインポートします")
    parser.add_argument("--operator", help="オペレーターキー (例: kyoto_city)")
    parser.add_argument("--gtfs-zip", help="GTFSデータのZIPファイルパス")
    parser.add_argument("--all", action="store_true", help="全オペレーターをインポート")
    args = parser.parse_args()

    if args.all:
        data_dir = Path(__file__).resolve().parent.parent.parent / "data" / "gtfs"
        for op_key in settings.GTFS_SOURCES:
            zip_path = data_dir / f"{op_key}.zip"
            if zip_path.exists():
                import_gtfs(op_key, str(zip_path))
            else:
                print(f"[SKIP] {zip_path} not found. Download the GTFS zip first.")
    elif args.operator and args.gtfs_zip:
        import_gtfs(args.operator, args.gtfs_zip)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
