from datetime import datetime

from sqlalchemy import (
    Integer,
    String,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class DeviceStatusHistory(Base):
    __tablename__ = "devices_status_history"

    __table_args__ = (
        CheckConstraint("new_status IN ('UP', 'DOWN')", name="check_new_status"),
        CheckConstraint("old_status IS NULL OR old_status IN ('UP', 'DOWN')", name="check_old_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    device_id: Mapped[int] = mapped_column(Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=False)

    old_status: Mapped[str | None] = mapped_column(String(16), nullable=True)

    new_status: Mapped[str] = mapped_column(String(16), nullable=False)

    changed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
