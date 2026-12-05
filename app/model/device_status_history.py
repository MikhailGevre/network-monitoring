from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base
from app.model.device_status import DeviceStatus


class DeviceStatusHistory(Base):
    __tablename__ = "devices_status_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    device_uuid: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("devices.uuid", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    old_status: Mapped[DeviceStatus | None] = mapped_column(Enum(DeviceStatus, name="device_status"), nullable=True)

    new_status: Mapped[DeviceStatus] = mapped_column(Enum(DeviceStatus, name="device_status"), nullable=False)

    changed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
