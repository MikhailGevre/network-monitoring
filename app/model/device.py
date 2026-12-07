
from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, Enum, Integer, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base
from app.model.device_status import DeviceStatus


class Device(Base):
    __tablename__ = "devices"

    __table_args__ = (
        CheckConstraint("poll_interval >= 30", name="poll_interval_min_30"),
    )

    uuid: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)

    ip_address: Mapped[str] = mapped_column(String(45), unique=True, nullable=False)

    description: Mapped[str | None] = mapped_column(String(500), nullable=True)

    status: Mapped[DeviceStatus] = mapped_column(
        Enum(DeviceStatus, name="device_status"),
        nullable=False,
        default=DeviceStatus.DOWN,
        server_default=DeviceStatus.DOWN.value
    )

    poll_interval: Mapped[int] = mapped_column(Integer, nullable=False, default=30, server_default="30")

    is_monitoring: Mapped[bool] = mapped_column(nullable=False,default=True,server_default="true")

    dt_created: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    dt_updated: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )

    dt_last_poll: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    dt_last_success: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)