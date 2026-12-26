
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime


class SignupRequest(BaseModel):

    name: str = Field(min_length=2, max_length=100)

    email: EmailStr

    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):

    email: EmailStr

    password: str



class UserResponse(BaseModel):

    id: int
    name: str
    email: EmailStr
    role: str

    created_at: datetime

    avatar_type: str
    avatar_id: str | None
    avatar_url: str | None

    backdrop_url: str | None

    model_config = {
        "from_attributes": True
    }



class TokenResponse(BaseModel):

    token: str
    user: UserResponse
    is_new: bool = False


class GoogleLoginRequest(BaseModel):

    credential: str
