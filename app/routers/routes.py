from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.route_history import RouteHistory
from app.schemas.route import (
    HistoryFilters,
    RouteHistoryRead,
    RouteRequest,
    RouteResponse,
)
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


@router.get("/history", response_model=list[RouteHistoryRead])
def list_history(
    filters: Annotated[HistoryFilters, Query()],
    db: Annotated[Session, Depends(get_db)],
) -> Sequence[RouteHistory]:
    """List persisted route queries, newest first."""
    return route_service.list_history(
        db,
        source=filters.source,
        destination=filters.destination,
        limit=filters.limit,
        date_from=filters.date_from,
        date_to=filters.date_to,
    )
