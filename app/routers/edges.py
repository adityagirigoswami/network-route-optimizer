"""HTTP endpoints for edges."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.edge import Edge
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
