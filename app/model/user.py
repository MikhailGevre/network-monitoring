import uuid as uuid_pkg
from datetime import datetime

from sqlalchemy import Integer, String, DateTime, func, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class User(Base):
    __tablename__ = "users"

    uuid: Mapped[uuid_pkg.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid_pkg.uuid4)

    login: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)

    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    fio: Mapped[str] = mapped_column(String(255), nullable=False)

    status: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    dt_created: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    dt_updated: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(),
                                                 onupdate=func.now(),
                                                 nullable=False
                                                 )
