"""HTTP endpoints for nodes."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.node import Node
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
