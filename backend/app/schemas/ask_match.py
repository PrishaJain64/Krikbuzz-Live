from pydantic import BaseModel, Field


class AskMatchRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class AskMatchResponse(BaseModel):
    answer: str