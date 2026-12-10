"""Edge model: a directed, latency-weighted link between two nodes."""

from sqlalchemy import BigInteger, CheckConstraint, Float, ForeignKey, Index, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.mixins import IdMixin, TimestampMixin
from app.models.node import Node


class Edge(IdMixin, TimestampMixin, Base):
    __tablename__ = "edges"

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
    latency: Mapped[float] = mapped_column(Float, nullable=False)

    source: Mapped[Node] = relationship(foreign_keys=[source_id], lazy="joined")
    destination: Mapped[Node] = relationship(foreign_keys=[destination_id], lazy="joined")

    __table_args__ = (
        CheckConstraint("latency > 0", name="ck_edge_latency_positive"),
        CheckConstraint("source_id <> destination_id", name="ck_edge_no_self_loop"),
        Index(
            "uq_edge_pair_active",
            "source_id",
            "destination_id",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
        ),
    )

    def __repr__(self) -> str:
        return f"<Edge id={self.id} {self.source_id}->{self.destination_id} latency={self.latency}>"