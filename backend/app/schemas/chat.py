from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    text: str = Field(min_length=1, max_length=500)


class ChatResponse(BaseModel):
    id: int
    match_id: str
    user_id: int
    name: str
    text: str
    moderation_status: str

    model_config = {"from_attributes": True}