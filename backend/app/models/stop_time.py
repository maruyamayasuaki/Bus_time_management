from sqlalchemy import String, Integer, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class StopTime(Base):
    __tablename__ = "stop_times"

    id: Mapped[int] = mapped_column(primary_key=True)
    trip_id: Mapped[int] = mapped_column(ForeignKey("trips.id"), index=True)
    stop_id: Mapped[int] = mapped_column(ForeignKey("stops.id"), index=True)
    arrival_time: Mapped[str | None] = mapped_column(String(8))   # HH:MM:SS
    departure_time: Mapped[str] = mapped_column(String(8))         # HH:MM:SS
    stop_sequence: Mapped[int] = mapped_column(Integer)

    trip: Mapped["Trip"] = relationship("Trip", back_populates="stop_times")
    stop: Mapped["Stop"] = relationship("Stop", back_populates="stop_times")

    __table_args__ = (
        Index("ix_stop_times_stop_departure", "stop_id", "departure_time"),
        Index("ix_stop_times_trip_sequence", "trip_id", "stop_sequence"),
    )
