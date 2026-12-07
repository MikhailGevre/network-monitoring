import ipaddress
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.model.device_status import DeviceStatus


class DeviceCreate(BaseModel):
    ip_address: str = Field(min_length=5, max_length=45)
    description: str | None = Field(default=None, max_length=500)
    poll_interval: int = Field(default=30, ge=30)

    @field_validator("ip_address")
    @classmethod
    def validate_ip(cls, value: str) -> str:
        try:
            ipaddress.ip_address(value)
        except ValueError as e:
            raise ValueError("Invalid IP address format") from e
        return value


class DeviceUpdate(BaseModel):
    ip_address: str | None = Field(default=None, min_length=5, max_length=45)
    description: str | None = Field(default=None, max_length=500)
    poll_interval: int | None = Field(default=None, ge=30)
    is_monitoring: bool | None = None

    @field_validator("ip_address")
    @classmethod
    def validate_ip(cls, value: str | None) -> str | None:
        if value is None:
            return None
        try:
            ipaddress.ip_address(value)
        except ValueError as e:
            raise ValueError("Invalid IP address format") from e
        return value

class DeviceBatchCreate(BaseModel):
    devices: list[DeviceCreate] = Field(min_length=1, max_length=100)

class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: UUID
    ip_address: str
    description: str | None
    status: DeviceStatus
    poll_interval: int
    is_monitoring: bool
    dt_created: datetime
    dt_updated: datetime
    dt_last_poll: datetime | None
    dt_last_success: datetime | None