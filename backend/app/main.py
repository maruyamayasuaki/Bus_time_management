from fastapi import FastAPI
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler

from app.core.security import limiter, setup_security
from app.core.database import Base, engine
from app.api.routes import search, health
import app.models  # noqa: ensure all models are registered

app = FastAPI(
    title="京都バス横断検索 API",
    description="複数のバス会社の時刻表を横断的に検索するAPI",
    version="1.0.0",
)

# セキュリティ設定（CORS等）
setup_security(app)

# レートリミット設定
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# APIルーター登録
app.include_router(search.router)
app.include_router(health.router)


@app.on_event("startup")
async def on_startup():
    # テーブル作成（開発用。本番はAlembicを使用）
    Base.metadata.create_all(bind=engine)
