from pydantic import BaseModel, Field

from app.schema.user_schema import UserResponse


class LoginRequest(BaseModel):
    login: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=6)


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=1)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class AuthResponse(TokenResponse):
    user: UserResponse