from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.node import Node
from app.schemas.common import LimitFilter
from app.schemas.node import NodeCreate, NodeRead
from app.services import node as node_service

router = APIRouter(prefix="/nodes", tags=["nodes"])


@router.post("", response_model=NodeRead, status_code=status.HTTP_201_CREATED)
def create_node(
    payload: NodeCreate,
    db: Annotated[Session, Depends(get_db)],
) -> Node:
    """Create a network node.

    The ORM object is returned as-is; ``response_model`` validates it into a
    ``NodeRead`` and serialises the response.
    """
    return node_service.create_node(db, payload.name)


@router.get("", response_model=list[NodeRead])
def list_nodes(
    filters: Annotated[LimitFilter, Query()],
    db: Annotated[Session, Depends(get_db)],
) -> Sequence[Node]:
    """List live nodes."""
    return node_service.list_nodes(db, limit=filters.limit)


@router.delete("/{node_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_node(
    node_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> None:
    """Soft-delete a node and every edge touching it."""
    node_service.delete_node(db, node_id)
