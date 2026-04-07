from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field
import re


class SearchType(str, Enum):
    current = "current"
    departure = "departure"
    arrival = "arrival"


class SearchRequest(BaseModel):
    origin_stop_normalized_name: str = Field(
        min_length=1,
        max_length=100,
        description="出発停留所の正規化名",
    )
    destination_stop_normalized_name: str = Field(
        min_length=1,
        max_length=100,
        description="到着停留所の正規化名",
    )
    search_type: SearchType = SearchType.current
    time: Optional[str] = Field(
        default=None,
        pattern=r"^\d{2}:\d{2}$",
        description="検索時刻 HH:MM（departure/arrival時に使用）",
    )
    date: Optional[str] = Field(
        default=None,
        pattern=r"^\d{4}-\d{2}-\d{2}$",
        description="検索日付 YYYY-MM-DD（省略時は今日）",
    )
    limit: int = Field(default=20, ge=1, le=100)


class TimetableResult(BaseModel):
    operator_name: str
    route_short_name: Optional[str]
    route_long_name: Optional[str]
    trip_headsign: Optional[str]
    departure_time: str   # HH:MM
    arrival_time: Optional[str]  # HH:MM
    travel_minutes: Optional[int]

    model_config = {"from_attributes": True}
