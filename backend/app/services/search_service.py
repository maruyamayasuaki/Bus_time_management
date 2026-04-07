import datetime
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, and_, or_

from app.models import Stop, Trip, StopTime, Route, Operator, Calendar, CalendarDate
from app.schemas.search import SearchRequest, SearchType, TimetableResult


def _time_to_minutes(time_str: str) -> int:
    """HH:MM:SS または HH:MM を分単位に変換"""
    parts = time_str.split(":")
    h, m = int(parts[0]), int(parts[1])
    return h * 60 + m


def _minutes_to_hhmm(minutes: int) -> str:
    """分をHH:MM形式に変換"""
    h = (minutes // 60) % 24
    m = minutes % 60
    return f"{h:02d}:{m:02d}"


def _get_active_service_ids(db: Session, search_date: datetime.date) -> set[str]:
    """指定日に運行しているservice_idの集合を取得"""
    weekday = search_date.weekday()  # 0=Monday ... 6=Sunday
    weekday_col_map = {
        0: Calendar.monday,
        1: Calendar.tuesday,
        2: Calendar.wednesday,
        3: Calendar.thursday,
        4: Calendar.friday,
        5: Calendar.saturday,
        6: Calendar.sunday,
    }
    active_col = weekday_col_map[weekday]

    # calendar.txt から基本的に運行しているservice_id
    base_services = db.execute(
        select(Calendar.service_id).where(
            and_(
                active_col == True,
                Calendar.start_date <= search_date,
                Calendar.end_date >= search_date,
            )
        )
    ).scalars().all()
    active_ids = set(base_services)

    # calendar_dates.txt の例外処理
    exceptions = db.execute(
        select(CalendarDate.service_id, CalendarDate.exception_type).where(
            CalendarDate.date == search_date
        )
    ).all()

    for service_id, exc_type in exceptions:
        if exc_type == 1:
            active_ids.add(service_id)
        elif exc_type == 2:
            active_ids.discard(service_id)

    return active_ids


def search_timetable(db: Session, req: SearchRequest) -> list[TimetableResult]:
    """横断時刻表検索"""
    # 検索日の決定
    if req.date:
        search_date = datetime.date.fromisoformat(req.date)
    else:
        search_date = datetime.date.today()

    # 検索基準時刻の決定（HH:MM → 分）
    if req.search_type == SearchType.current:
        now = datetime.datetime.now()
        base_minutes = now.hour * 60 + now.minute
    elif req.time:
        h, m = req.time.split(":")
        base_minutes = int(h) * 60 + int(m)
    else:
        base_minutes = 0

    active_service_ids = _get_active_service_ids(db, search_date)
    if not active_service_ids:
        return []

    # 出発停留所・到着停留所の検索（正規化名で複数会社を横断）
    origin_stops = db.execute(
        select(Stop).where(Stop.normalized_name == req.origin_stop_normalized_name)
    ).scalars().all()

    dest_stops = db.execute(
        select(Stop).where(Stop.normalized_name == req.destination_stop_normalized_name)
    ).scalars().all()

    if not origin_stops or not dest_stops:
        return []

    origin_stop_ids = {s.id for s in origin_stops}
    dest_stop_ids = {s.id for s in dest_stops}

    # 出発停留所を通るstop_timesをoperator_idでグループ化して絞り込み
    # 同じtrip内で出発→到着の順序になっているものを検索
    results: list[TimetableResult] = []

    # origin に停車する stop_time を取得
    origin_sttimes = (
        db.execute(
            select(StopTime)
            .join(StopTime.trip)
            .join(Trip.route)
            .join(Route.operator)
            .where(StopTime.stop_id.in_(origin_stop_ids))
        )
        .scalars()
        .all()
    )

    trip_to_origin: dict[int, StopTime] = {}
    for st in origin_sttimes:
        trip = st.trip
        if trip.service_id not in active_service_ids:
            continue
        dep_minutes = _time_to_minutes(st.departure_time)
        if req.search_type == SearchType.arrival:
            # 到着時刻検索の場合は後でフィルタリングするので一旦全て
            trip_to_origin[trip.id] = st
        else:
            if dep_minutes >= base_minutes:
                trip_to_origin[trip.id] = st

    if not trip_to_origin:
        return []

    # 対象trip内でdestinationに停車するstop_timesを取得
    dest_sttimes = db.execute(
        select(StopTime).where(
            and_(
                StopTime.trip_id.in_(list(trip_to_origin.keys())),
                StopTime.stop_id.in_(dest_stop_ids),
            )
        )
    ).scalars().all()

    trip_to_dest: dict[int, StopTime] = {}
    for st in dest_sttimes:
        trip_to_dest[st.trip_id] = st

    # 出発・到着が揃っていて、出発sequence < 到着sequenceのものを抽出
    for trip_id, origin_st in trip_to_origin.items():
        dest_st = trip_to_dest.get(trip_id)
        if not dest_st:
            continue
        if origin_st.stop_sequence >= dest_st.stop_sequence:
            continue

        dep_minutes = _time_to_minutes(origin_st.departure_time)
        arr_minutes = _time_to_minutes(dest_st.arrival_time or dest_st.departure_time)

        if req.search_type == SearchType.arrival and req.time:
            if arr_minutes > base_minutes:
                continue

        trip = origin_st.trip
        route = trip.route
        operator = route.operator

        travel_min = arr_minutes - dep_minutes if arr_minutes >= dep_minutes else None

        results.append(
            TimetableResult(
                operator_name=operator.name,
                route_short_name=route.route_short_name,
                route_long_name=route.route_long_name,
                trip_headsign=trip.trip_headsign,
                departure_time=_minutes_to_hhmm(dep_minutes),
                arrival_time=_minutes_to_hhmm(arr_minutes),
                travel_minutes=travel_min,
            )
        )

    # 出発時刻順にソート
    results.sort(key=lambda r: r.departure_time)
    return results[: req.limit]


def search_stops(db: Session, query: str) -> list:
    """停留所名で検索（オートコンプリート用）"""
    stops = db.execute(
        select(Stop, Operator.name.label("operator_name"))
        .join(Stop.operator)
        .where(
            or_(
                Stop.stop_name.contains(query),
                Stop.normalized_name.contains(query),
            )
        )
        .limit(20)
    ).all()
    return stops
