from datetime import datetime
from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Operator(Base):
    __tablename__ = "operators"

    id: Mapped[int] = mapped_column(primary_key=True)
    operator_key: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(100))
    gtfs_source_url: Mapped[str | None] = mapped_column(String(500))
    last_updated: Mapped[datetime | None] = mapped_column(DateTime)

    stops: Mapped[list["Stop"]] = relationship("Stop", back_populates="operator")
    routes: Mapped[list["Route"]] = relationship("Route", back_populates="operator")
