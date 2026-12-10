from collections.abc import Sequence

from sqlalchemy import func, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import DuplicateError, NotFoundError, UnknownNodeError
from app.models.edge import Edge
from app.models.node import Node


def get_node_by_name(db: Session, name: str) -> Node | None:
    """Return the live node with this name, matched case-insensitively."""
    return db.scalar(
        select(Node).where(
            func.lower(Node.name) == name.lower(),
            Node.deleted_at.is_(None),
        )
    )


def require_node_by_name(db: Session, name: str) -> Node:
    """Return the live node with this name, or raise."""
    node = get_node_by_name(db, name)
    if node is None:
        raise UnknownNodeError(f"Node '{name}' not found")
    return node


def create_node(db: Session, name: str) -> Node:
    """Create a node.

    Raises:
        DuplicateError: a live node already uses this name.
    """
    if get_node_by_name(db, name) is not None:
        raise DuplicateError(f"Node '{name}' already exists")

    node = Node(name=name)
    db.add(node)
    try:
        db.commit()
    except IntegrityError as exc:
        # for the race condition
        db.rollback()
        raise DuplicateError(f"Node '{name}' already exists") from exc

    return node


def list_nodes(db: Session, *, limit: int = 50) -> Sequence[Node]:
    """Return live nodes, oldest first."""
    statement = (
        select(Node).where(Node.deleted_at.is_(None)).order_by(Node.id).limit(limit)
    )
    return db.scalars(statement).all()


def delete_node(db: Session, node_id: int) -> None:
    """Soft-delete a node and every edge touching it, in one transaction.

    Raises:
        NotFoundError: no live node with this id.
    """
    node = db.get(Node, node_id)
    if node is None or node.deleted_at is not None:
        raise NotFoundError(f"Node {node_id} not found")

    # ON DELETE CASCADE never fires for a soft delete, so cascade explicitly.
    db.execute(
        update(Edge)
        .where(
            or_(Edge.source_id == node_id, Edge.destination_id == node_id),
            Edge.deleted_at.is_(None),
        )
        .values(deleted_at=func.now())
    )
    node.deleted_at = func.now()
    db.commit()
