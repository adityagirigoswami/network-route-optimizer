"""RouteHistory model: a record of one successful shortest-route query."""

from typing import Any
from datetime import datetime

from sqlalchemy import BigInteger, Float, ForeignKey , DateTime, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.mixins import IdMixin
from app.models.node import Node


class RouteHistory(IdMixin, Base):
    __tablename__ = "route_history"

    source_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("nodes.id", ondelete="CASCADE"),
        nullable=False,
    )
    destination_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("nodes.id", ondelete="CASCADE"),
        nullable=False,
    )
    total_latency: Mapped[float] = mapped_column(Float, nullable=False)
    path: Mapped[list[Any]] = mapped_column(JSONB, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    source: Mapped[Node] = relationship(foreign_keys=[source_id], lazy="joined")
    destination: Mapped[Node] = relationship(foreign_keys=[destination_id], lazy="joined")

    def __repr__(self) -> str:
        return f"<RouteHistory id={self.id} {self.source_id}->{self.destination_id}>"