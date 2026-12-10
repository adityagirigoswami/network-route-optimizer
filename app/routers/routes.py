"""HTTP endpoints for route queries."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.route import RouteRequest, RouteResponse
from app.services import route as route_service

router = APIRouter(prefix="/routes", tags=["routes"])


@router.post("/shortest", response_model=RouteResponse, status_code=status.HTTP_200_OK)
def shortest_route(
    payload: RouteRequest,
    db: Annotated[Session, Depends(get_db)],
) -> RouteResponse:
    """Compute the minimum-latency route between two nodes."""
    record = route_service.find_shortest_route(db, payload.source, payload.destination)
    return RouteResponse(total_latency=record.total_latency, path=record.path)
