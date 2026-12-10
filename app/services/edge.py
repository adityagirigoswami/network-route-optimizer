"""Business logic for edges."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import DuplicateError, NodeNotFoundError
from app.models.edge import Edge
from app.models.node import Node
from app.services import node as node_service


def _require_node(db: Session, name: str) -> Node:
    """Return the live node with this name, or raise."""
    node = node_service.get_node_by_name(db, name)
    if node is None:
        raise NodeNotFoundError(f"Node '{name}' not found")
    return node


def create_edge(db: Session, source_name: str, destination_name: str, latency: float) -> Edge:
    """Create a directed edge between two existing nodes.

    Raises:
        NodeNotFoundError: either endpoint is missing or deleted.
        DuplicateError: this directed pair already exists.
    """
    source = _require_node(db, source_name)
    destination = _require_node(db, destination_name)

    existing = db.scalar(
        select(Edge).where(
            Edge.source_id == source.id,
            Edge.destination_id == destination.id,
            Edge.deleted_at.is_(None),
        )
    )
    if existing is not None:
        raise DuplicateError(
            f"Edge from '{source.name}' to '{destination.name}' already exists"
        )

    edge = Edge(source=source, destination=destination, latency=latency)
    db.add(edge)
    try:
        db.commit()
    except IntegrityError as exc:
        # Lost a race, or hit a constraint we did not anticipate. Only the
        # unique index maps to a client error; anything else is a bug.
        db.rollback()
        constraint = getattr(getattr(exc.orig, "diag", None), "constraint_name", None)
        if constraint == "uq_edge_pair_active":
            raise DuplicateError(
                f"Edge from '{source.name}' to '{destination.name}' already exists"
            ) from exc
        raise

    return edge
