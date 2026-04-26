"""
ヤサカバス 手動データインポートスクリプト

使い方:
  1. data/manual/yasaka_timetable.csv を作成（後述のフォーマット）
  2. python scripts/yasaka_manual_importer.py

CSVフォーマット (data/manual/yasaka_timetable.csv):
  route_name,trip_headsign,departure_stop,arrival_stop,departure_time,arrival_time,service_type,days_of_week
  11,桂坂中央,樫原鴫谷,桂御陵坂,06:30,06:38,平日,月火水木金
  11,桂坂中央,樫原鴫谷,桂御陵坂,07:00,07:08,平日,月火水木金
  11,桂坂中央,樫原鴫谷,桂御陵坂,08:00,08:08,土休日,土日

フィールド説明:
  - route_name: 路線番号
  - trip_headsign: 行先（〜行き）
  - departure_stop: 出発停留所名
  - arrival_stop: 到着停留所名
  - departure_time: 出発時刻（HH:MM）
  - arrival_time: 到着時刻（HH:MM）
  - service_type: 運行タイプ（平日/土休日）
  - days_of_week: 運行曜日（月火水木金 or 土日）
"""

import csv
import sys
import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.database import SessionLocal, Base, engine
from app.models import Operator, Stop, Route, Trip, StopTime, Calendar
from scripts.gtfs_importer import normalize_stop_name


def import_yasaka_manual(csv_path: str) -> None:
    """ヤサカバスの手動データをCSVからインポート"""
    print("=== Importing Yasaka Bus (manual data) ===")
    print(f"  Source: {csv_path}")

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # オペレーター登録
        operator = db.query(Operator).filter_by(operator_key="yasaka").first()
        if not operator:
            operator = Operator(
                operator_key="yasaka",
                name="ヤサカバス",
                gtfs_source_url=None,  # 手動入力のためURL無し
            )
            db.add(operator)
            db.flush()
            print(f"  Created operator: {operator.name}")
        else:
            print(f"  Operator already exists (id={operator.id})")

        # CSVを読み込み
        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        if not rows:
            print("  [ERROR] CSV is empty")
            return

        # 停留所の抽出と登録
        stops_map: dict[str, Stop] = {}
        unique_stops = set()
        for row in rows:
            unique_stops.add(row["departure_stop"])
            unique_stops.add(row["arrival_stop"])

        for stop_name in unique_stops:
            existing = (
                db.query(Stop)
                .filter_by(
                    operator_id=operator.id, normalized_name=normalize_stop_name(stop_name)
                )
                .first()
            )
            if not existing:
                stop = Stop(
                    operator_id=operator.id,
                    stop_id=f"yasaka_{normalize_stop_name(stop_name)}",
                    stop_name=stop_name,
                    normalized_name=normalize_stop_name(stop_name),
                    stop_lat=None,
                    stop_lon=None,
                )
                db.add(stop)
                stops_map[stop_name] = stop
            else:
                stops_map[stop_name] = existing

        db.flush()
        print(f"  Registered {len(stops_map)} stops")

        # 路線の抽出と登録
        routes_map: dict[str, Route] = {}
        unique_routes = {row["route_name"] for row in rows}

        for route_name in unique_routes:
            existing = (
                db.query(Route)
                .filter_by(operator_id=operator.id, route_id=f"yasaka_{route_name}")
                .first()
            )
            if not existing:
                route = Route(
                    operator_id=operator.id,
                    route_id=f"yasaka_{route_name}",
                    route_short_name=route_name,
                    route_long_name=None,
                )
                db.add(route)
                routes_map[route_name] = route
            else:
                routes_map[route_name] = existing

        db.flush()
        print(f"  Registered {len(routes_map)} routes")

        # サービスカレンダーの登録
        service_ids = set()
        for row in rows:
            service_type = row["service_type"]
            days = row["days_of_week"]
            service_id = f"yasaka_{service_type}"

            if service_id not in service_ids:
                existing = (
                    db.query(Calendar)
                    .filter_by(operator_id=operator.id, service_id=service_id)
                    .first()
                )
                if not existing:
                    # 平日: 月〜金、土休日: 土日
                    is_weekday = "平日" in service_type
                    calendar = Calendar(
                        operator_id=operator.id,
                        service_id=service_id,
                        monday=is_weekday,
                        tuesday=is_weekday,
                        wednesday=is_weekday,
                        thursday=is_weekday,
                        friday=is_weekday,
                        saturday=not is_weekday,
                        sunday=not is_weekday,
                        start_date=datetime.date(2024, 1, 1),
                        end_date=datetime.date(2025, 12, 31),
                    )
                    db.add(calendar)
                    service_ids.add(service_id)

        db.flush()
        print(f"  Registered {len(service_ids)} service calendars")

        # Tripとstop_timesの登録
        trip_counter = 1
        for row in rows:
            route_name = row["route_name"]
            trip_headsign = row["trip_headsign"]
            dep_stop = row["departure_stop"]
            arr_stop = row["arrival_stop"]
            dep_time = row["departure_time"]
            arr_time = row["arrival_time"]
            service_type = row["service_type"]

            service_id = f"yasaka_{service_type}"
            trip_id = f"yasaka_trip_{trip_counter}"
            trip_counter += 1

            route = routes_map[route_name]

            # Trip作成
            trip = Trip(
                operator_id=operator.id,
                route_id=route.id,
                trip_id=trip_id,
                service_id=service_id,
                trip_headsign=trip_headsign,
                direction_id=0,
            )
            db.add(trip)
            db.flush()

            # 出発stop_time
            st1 = StopTime(
                trip_id=trip.id,
                stop_id=stops_map[dep_stop].id,
                arrival_time=dep_time + ":00",
                departure_time=dep_time + ":00",
                stop_sequence=1,
            )
            db.add(st1)

            # 到着stop_time
            st2 = StopTime(
                trip_id=trip.id,
                stop_id=stops_map[arr_stop].id,
                arrival_time=arr_time + ":00",
                departure_time=arr_time + ":00",
                stop_sequence=2,
            )
            db.add(st2)

        operator.last_updated = datetime.datetime.utcnow()
        db.commit()
        print(f"  Done! Imported {trip_counter - 1} trips for Yasaka Bus")

    except Exception as e:
        db.rollback()
        print(f"  [ERROR] Import failed: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        db.close()


def main():
    csv_path = Path(__file__).resolve().parent.parent.parent / "data" / "manual" / "yasaka_timetable.csv"

    if not csv_path.exists():
        print(f"[ERROR] CSV file not found: {csv_path}")
        print("\nPlease create the CSV file with the following format:")
        print("route_name,trip_headsign,departure_stop,arrival_stop,departure_time,arrival_time,service_type,days_of_week")
        print("11,桂坂中央,樫原鴫谷,桂御陵坂,06:30,06:38,平日,月火水木金")
        sys.exit(1)

    import_yasaka_manual(str(csv_path))


if __name__ == "__main__":
    main()
