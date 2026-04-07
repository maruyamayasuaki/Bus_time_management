import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from app.core.database import get_db
from app.models.operator import Operator

router = APIRouter(prefix="/api/v1", tags=["health"])


@router.get("/health")
async def health(db: Session = Depends(get_db)) -> dict:
    """ヘルスチェック・データ最終更新日時"""
    operators = db.execute(
        select(Operator.name, Operator.last_updated)
    ).all()

    return {
        "status": "ok",
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "operators": [
            {"name": name, "last_updated": lu.isoformat() if lu else None}
            for name, lu in operators
        ],
    }
