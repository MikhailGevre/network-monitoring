
from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base
from app.model.device_status import DeviceStatus


class MonitoringCheck(Base):
    __tablename__ = "monitoring_checks"

    uuid: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid4
    )

    device_uuid: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("devices.uuid", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    status: Mapped[DeviceStatus] = mapped_column(
        Enum(DeviceStatus, name="device_status"),
        nullable=False
    )

    response_time: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )