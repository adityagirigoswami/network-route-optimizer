"""Business logic for route queries."""

from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.orm import Session, aliased

from app.core.exceptions import NotFoundError
from app.models.edge import Edge
from app.models.node import Node
from app.models.route_history import RouteHistory
from app.services import node as node_service
from app.services.graph import Adjacency, shortest_path

LATENCY_PRECISION = 3


def _load_adjacency(db: Session) -> Adjacency:
    """Build the adjacency list from live edges between live nodes."""
    source_node = aliased(Node)
    destination_node = aliased(Node)

    rows = db.execute(
        select(Edge.source_id, Edge.destination_id, Edge.latency)
        .join(source_node, source_node.id == Edge.source_id)
        .join(destination_node, destination_node.id == Edge.destination_id)
        .where(
            Edge.deleted_at.is_(None),
            source_node.deleted_at.is_(None),
            destination_node.deleted_at.is_(None),
        )
    ).all()

    adjacency: dict[int, list[tuple[int, float]]] = defaultdict(list)
    for source_id, destination_id, latency in rows:
        adjacency[source_id].append((destination_id, latency))
    return adjacency


def _names_for(db: Session, node_ids: list[int]) -> list[str]:
    """Return node names in the same order as the given ids."""
    rows = db.execute(select(Node.id, Node.name).where(Node.id.in_(node_ids))).all()
    by_id = dict(rows)
    return [by_id[node_id] for node_id in node_ids]


def find_shortest_route(db: Session, source_name: str, destination_name: str) -> RouteHistory:
    """Compute the minimum-latency route and persist the query.

    Raises:
        UnknownNodeError: either endpoint is missing or deleted.
        NotFoundError: no path exists in the current graph.
    """
    source = node_service.require_node_by_name(db, source_name)
    destination = node_service.require_node_by_name(db, destination_name)

    result = shortest_path(_load_adjacency(db), source.id, destination.id)
    if result is None:
        raise NotFoundError(f"No path exists between {source.name} and {destination.name}")

    total_latency, path_ids = result
    record = RouteHistory(
        source_id=source.id,
        destination_id=destination.id,
        total_latency=round(total_latency, LATENCY_PRECISION),
        path=_names_for(db, path_ids),
    )
    db.add(record)
    db.commit()
    return record
