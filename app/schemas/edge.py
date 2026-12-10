from pydantic import BaseModel, Field, field_validator, model_validator

from app.schemas.common import NodeNamesMixin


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


class EdgeRead(NodeNamesMixin):
    id: int
    source: str
    destination: str
    latency: float
