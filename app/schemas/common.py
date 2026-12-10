"""Shared schema building blocks."""

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.node import Node


class NodeNamesMixin(BaseModel):
    """Renders related Node objects as their names."""

    model_config = ConfigDict(from_attributes=True)

    @field_validator("source", "destination", mode="before", check_fields=False)
    @classmethod
    def node_to_name(cls, value: Node) -> str:
        return value.name


class LimitFilter(BaseModel):
    """Shared page-size parameter for list endpoints."""

    limit: int = Field(default=50, ge=1, le=200)
