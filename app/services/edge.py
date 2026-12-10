from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, aliased

from app.core.exceptions import DuplicateError, NotFoundError
from app.models.edge import Edge
from app.models.node import Node
from app.services import node as node_service


def create_edge(db: Session, source_name: str, destination_name: str, latency: float) -> Edge:
    """Create a directed edge between two existing nodes.

    Raises:
        UnknownNodeError: either endpoint is missing or deleted.
        DuplicateError: this directed pair already exists.
    """
    source = node_service.require_node_by_name(db, source_name)
    destination = node_service.require_node_by_name(db, destination_name)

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


def list_edges(db: Session, *, limit: int = 50) -> Sequence[Edge]:
    """Return live edges between live nodes, oldest first."""
    source_node = aliased(Node)
    destination_node = aliased(Node)

    statement = (
        select(Edge)
        .join(source_node, source_node.id == Edge.source_id)
        .join(destination_node, destination_node.id == Edge.destination_id)
        .where(
            Edge.deleted_at.is_(None),
            source_node.deleted_at.is_(None),
            destination_node.deleted_at.is_(None),
        )
        .order_by(Edge.id)
        .limit(limit)
    )
    return db.scalars(statement).unique().all()


def delete_edge(db: Session, edge_id: int) -> None:
    """Soft-delete a single edge.

    Raises:
        NotFoundError: no live edge with this id.
    """
    edge = db.get(Edge, edge_id)
    if edge is None or edge.deleted_at is not None:
        raise NotFoundError(f"Edge {edge_id} not found")

    edge.deleted_at = func.now()
    db.commit()
