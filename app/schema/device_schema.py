
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.model.device_status import DeviceStatus


class DeviceCreate(BaseModel):
    ip_address: str = Field(min_length=5, max_length=45)
    description: str | None = Field(default=None, max_length=500)
    poll_interval: int = Field(default=30, ge=30)


class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: UUID
    ip_address: str
    description: str | None
    status: DeviceStatus
    poll_interval: int
    dt_created: datetime
    dt_updated: datetime
    dt_last_poll: datetime | None
    dt_last_success: datetime | None


class DeviceUpdate(BaseModel):
    ip_address: str = Field(default=None, min_length=5, max_length=45)
    description: str | None = Field(default=None, max_length=500)
    poll_interval: int = Field(default=None, ge=30)