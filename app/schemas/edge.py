"""Request and response schemas for edges."""

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.models.node import Node


class EdgeCreate(BaseModel):
    """Request body for POST /edges."""

    source: str = Field(min_length=1, max_length=255)
    destination: str = Field(min_length=1, max_length=255)
    latency: float = Field(gt=0)

    @field_validator("source", "destination")
    @classmethod
    def strip_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("must not be blank")
        return cleaned

    @model_validator(mode="after")
    def reject_self_loop(self) -> "EdgeCreate":
        if self.source.lower() == self.destination.lower():
            raise ValueError("source and destination must differ")
        return self


class EdgeRead(BaseModel):
    """Response body for an edge."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    destination: str
    latency: float

    @field_validator("source", "destination", mode="before")
    @classmethod
    def node_to_name(cls, value: Node) -> str:
        """Replace the related Node object with its name."""
        return value.name
