from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.model.device import Device
from app.model.device_status import DeviceStatus


class DeviceRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, device: Device) -> Device:
        self.session.add(device)
        await self.session.flush()
        await self.session.refresh(device)
        return device

    async def get_by_uuid(self, device_uuid: UUID) -> Device | None:
        result = await self.session.execute(
            select(Device).where(Device.uuid == device_uuid)
        )
        return result.scalar_one_or_none()

    async def get_by_ip(self, ip_address: str) -> Device | None:
        result = await self.session.execute(
            select(Device).where(Device.ip_address == ip_address)
        )
        return result.scalar_one_or_none()

    async def get_all(self, offset: int = 0, limit: int = 100, status_filter: DeviceStatus | None = None,
                      search: str | None = None,
                      ) -> list[Device]:
        stmt = select(Device).order_by(Device.dt_created.desc())

        if status_filter is not None:
            stmt = stmt.where(Device.status == status_filter)

        if search:
            stmt = stmt.where(Device.ip_address.ilike(f"%{search}%"))

        stmt = stmt.offset(offset).limit(limit)

        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_monitoring_devices(self, offset: int = 0, limit: int = 100) -> list[Device]:
        result = await self.session.execute(
            select(Device)
            .where(Device.is_monitoring == True)
            .order_by(Device.dt_created.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def exists_by_ip(self, ip_address: str, exclude_uuid: UUID | None = None) -> bool:
        query = select(Device.uuid).where(Device.ip_address == ip_address)

        if exclude_uuid is not None:
            query = query.where(Device.uuid != exclude_uuid)

        result = await self.session.execute(query)
        return result.scalar_one_or_none() is not None

    async def delete(self, device: Device) -> None:
        await self.session.delete(device)
        await self.session.flush()

    async def update(self, device: Device, data: dict[str, Any]) -> Device:
        for key, value in data.items():
            setattr(device, key, value)

        await self.session.flush()
        await self.session.refresh(device)

        return device
