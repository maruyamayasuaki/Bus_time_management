from typing import Optional
from pydantic import BaseModel


class StopResult(BaseModel):
    id: int
    stop_name: str
    normalized_name: str
    operator_name: str
    stop_lat: Optional[float]
    stop_lon: Optional[float]

    model_config = {"from_attributes": True}
