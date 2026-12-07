from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    login: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=6)
    fio: str = Field(min_length=2, max_length=255)


class UserUpdate(BaseModel):
    login: str | None = Field(default=None, min_length=5, max_length=255)
    password: str | None = Field(default=None, min_length=6)
    fio: str | None = Field(default=None, min_length=2, max_length=255)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: UUID
    login: str
    fio: str
    status: int
    dt_created: datetime
    dt_updated: datetime