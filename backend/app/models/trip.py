from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Trip(Base):
    __tablename__ = "trips"

    id: Mapped[int] = mapped_column(primary_key=True)
    operator_id: Mapped[int] = mapped_column(ForeignKey("operators.id"), index=True)
    route_id: Mapped[int] = mapped_column(ForeignKey("routes.id"), index=True)
    trip_id: Mapped[str] = mapped_column(String(100))
    service_id: Mapped[str] = mapped_column(String(100), index=True)
    trip_headsign: Mapped[str | None] = mapped_column(String(200))
    direction_id: Mapped[int | None] = mapped_column(Integer)

    route: Mapped["Route"] = relationship("Route", back_populates="trips")
    stop_times: Mapped[list["StopTime"]] = relationship(
        "StopTime", back_populates="trip", order_by="StopTime.stop_sequence"
    )
