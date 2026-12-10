from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.edge import Edge
from app.schemas.common import LimitFilter
from app.schemas.edge import EdgeCreate, EdgeRead
from app.services import edge as edge_service

router = APIRouter(prefix="/edges", tags=["edges"])


@router.post("", response_model=EdgeRead, status_code=status.HTTP_201_CREATED)
def create_edge(
    payload: EdgeCreate,
    db: Annotated[Session, Depends(get_db)],
) -> Edge:
    """Create a directed, latency-weighted link between two nodes."""
    return edge_service.create_edge(
        db, payload.source, payload.destination, payload.latency
    )


@router.get("", response_model=list[EdgeRead])
def list_edges(
    filters: Annotated[LimitFilter, Query()],
    db: Annotated[Session, Depends(get_db)],
) -> Sequence[Edge]:
    """List live edges between live nodes."""
    return edge_service.list_edges(db, limit=filters.limit)


@router.delete("/{edge_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_edge(
    edge_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> None:
    """Soft-delete an edge."""
    edge_service.delete_edge(db, edge_id)
