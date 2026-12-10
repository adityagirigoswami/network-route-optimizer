"""Business logic for nodes."""

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import DuplicateError, UnknownNodeError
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
