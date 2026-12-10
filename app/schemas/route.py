from datetime import UTC, datetime

from pydantic import BaseModel, Field, field_validator, model_validator

from app.schemas.common import LimitFilter, NodeNamesMixin


class RouteRequest(BaseModel):
    """Request body for POST /routes/shortest."""

    source: str = Field(min_length=1, max_length=255)
    destination: str = Field(min_length=1, max_length=255)

    @field_validator("source", "destination")
    @classmethod
    def strip_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("must not be blank")
        return cleaned


class RouteResponse(BaseModel):
    total_latency: float
    path: list[str]


class HistoryFilters(LimitFilter):
    """Query parameters for GET /routes/history."""

    source: str | None = None
    destination: str | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None

    @field_validator("source", "destination")
    @classmethod
    def strip_optional_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None

    @field_validator("date_from", "date_to")
    @classmethod
    def assume_utc(cls, value: datetime | None) -> datetime | None:
        """Treat a timezone-naive value as UTC."""
        if value is not None and value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value

    @model_validator(mode="after")
    def check_range(self) -> "HistoryFilters":
        if self.date_from and self.date_to and self.date_from > self.date_to:
            raise ValueError("date_from must not be after date_to")
        return self


class RouteHistoryRead(NodeNamesMixin):
    """One persisted route query."""

    id: int
    source: str
    destination: str
    total_latency: float
    path: list[str]
    created_at: datetime
