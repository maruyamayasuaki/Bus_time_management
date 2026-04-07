from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.database import get_db
from app.core.security import limiter
from app.schemas.search import SearchRequest, TimetableResult
from app.schemas.stop import StopResult
from app.services import search_service
from fastapi import Request

router = APIRouter(prefix="/api/v1", tags=["search"])


@router.post("/search/timetable", response_model=list[TimetableResult])
@limiter.limit("30/minute")
async def search_timetable(
    request: Request,
    body: SearchRequest,
    db: Session = Depends(get_db),
) -> list[TimetableResult]:
    """
    停留所間の全バス会社横断時刻表を検索します。

    - search_type=current: 現在時刻以降の便を表示
    - search_type=departure: 指定出発時刻以降の便を表示
    - search_type=arrival: 指定到着時刻までに到着する便を表示
    """
    return search_service.search_timetable(db, body)


@router.get("/stops/search", response_model=list[StopResult])
@limiter.limit("60/minute")
async def search_stops(
    request: Request,
    query: str = Query(min_length=1, max_length=100),
    db: Session = Depends(get_db),
) -> list[StopResult]:
    """停留所名でオートコンプリート検索"""
    raw = search_service.search_stops(db, query)
    results = []
    for stop, op_name in raw:
        results.append(
            StopResult(
                id=stop.id,
                stop_name=stop.stop_name,
                normalized_name=stop.normalized_name,
                operator_name=op_name,
                stop_lat=stop.stop_lat,
                stop_lon=stop.stop_lon,
            )
        )
    return results
