"""Request and response schemas for nodes."""


from pydantic import BaseModel, ConfigDict, Field, field_validator


class NodeCreate(BaseModel):
    """Request body for POST /nodes."""

    name: str = Field(min_length=1, max_length=255)

    @field_validator("name")
    @classmethod
    def strip_and_validate(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("name must not be blank")
        return cleaned


class NodeRead(BaseModel):
    """Response body for a node."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str