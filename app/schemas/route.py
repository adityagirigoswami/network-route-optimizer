"""Request and response schemas for route queries."""

from pydantic import BaseModel, Field, field_validator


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
    """Response body for a successful shortest-route query."""

    total_latency: float
    path: list[str]
