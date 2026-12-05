
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.model.device_status import DeviceStatus


class MonitoringCheckResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    device_uuid: UUID
    status: DeviceStatus
    response_time: float | None
    checked_at: datetime


class DeviceStatusHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    device_uuid: UUID
    old_status: DeviceStatus | None
    new_status: DeviceStatus
    changed_at: datetime