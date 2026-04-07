from sqlalchemy import String, Float, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Stop(Base):
    __tablename__ = "stops"

    id: Mapped[int] = mapped_column(primary_key=True)
    operator_id: Mapped[int] = mapped_column(ForeignKey("operators.id"), index=True)
    stop_id: Mapped[str] = mapped_column(String(100))
    stop_name: Mapped[str] = mapped_column(String(200))
    normalized_name: Mapped[str] = mapped_column(String(200), index=True)
    stop_lat: Mapped[float | None] = mapped_column(Float)
    stop_lon: Mapped[float | None] = mapped_column(Float)

    operator: Mapped["Operator"] = relationship("Operator", back_populates="stops")
    stop_times: Mapped[list["StopTime"]] = relationship("StopTime", back_populates="stop")

    __table_args__ = (
        Index("ix_stops_operator_stop_id", "operator_id", "stop_id", unique=True),
    )
