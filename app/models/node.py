"""Node model: a server in the network."""

from sqlalchemy import Index, String, text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base
from app.models.mixins import IdMixin, TimestampMixin


class Node(IdMixin, TimestampMixin, Base):
    __tablename__ = "nodes"

    name: Mapped[str] = mapped_column(String(255), nullable=False)


    __table_args__ = (
        Index(
            "uq_node_name_lower_active",
            text("lower(name)"),
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
        ),
    )

    def __repr__(self) -> str:
        return f"<Node id={self.id} name={self.name!r}>"