from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Route(Base):
    __tablename__ = "routes"

    id: Mapped[int] = mapped_column(primary_key=True)
    operator_id: Mapped[int] = mapped_column(ForeignKey("operators.id"), index=True)
    route_id: Mapped[str] = mapped_column(String(100))
    route_short_name: Mapped[str | None] = mapped_column(String(50))
    route_long_name: Mapped[str | None] = mapped_column(String(200))

    operator: Mapped["Operator"] = relationship("Operator", back_populates="routes")
    trips: Mapped[list["Trip"]] = relationship("Trip", back_populates="route")
