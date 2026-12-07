import re
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TerminalCreate(BaseModel):
    device_uuid: UUID
    mac: str = Field(min_length=17, max_length=17)
    model: str = Field(min_length=1, max_length=100)

    @field_validator("mac")
    @classmethod
    def validate_mac(cls, value: str) -> str:
        mac_pattern = re.compile(r"^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$")
        if not mac_pattern.match(value):
            raise ValueError("Invalid MAC address format. Expected format: XX:XX:XX:XX:XX:XX")
        return value.upper()


class TerminalUpdate(BaseModel):
    device_uuid: UUID | None = None
    mac: str | None = Field(default=None, min_length=17, max_length=17)
    model: str | None = Field(default=None, min_length=1, max_length=100)

    @field_validator("mac")
    @classmethod
    def validate_mac(cls, value: str | None) -> str | None:
        if value is None:
            return None
        mac_pattern = re.compile(r"^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$")
        if not mac_pattern.match(value):
            raise ValueError("Invalid MAC address format. Expected format: XX:XX:XX:XX:XX:XX")
        return value.upper()

class TerminalBatchCreate(BaseModel):
    terminals: list[TerminalCreate] = Field(min_length=1, max_length=100)


class TerminalResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: UUID
    device_uuid: UUID
    mac: str
    model: str
    status: str
    dt_created: datetime
    dt_updated: datetime
    dt_last_poll: datetime | None