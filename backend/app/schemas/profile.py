
from pydantic import BaseModel, Field


class ProfileUpdateRequest(BaseModel):

    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    avatar_id: str | None = Field(
        default=None,
        max_length=50
    )
