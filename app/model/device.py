from datetime import datetime

from sqlalchemy import String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, CheckConstraint

from app.database.base import Base


class Device(Base):
    __tablename__ = "devices"
    __table_args__ = (CheckConstraint("check_interval >= 30",name="check_interval_min_30"),)

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(String(255), nullable=False)

    ip_address: Mapped[str] = mapped_column(String(45), unique=True, nullable=False)

    check_interval: Mapped[int] = mapped_column(Integer,nullable=False,default=30)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
