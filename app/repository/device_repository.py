from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.model.device import Device
from typing import Any


class DeviceRepository:
    session: AsyncSession

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, device: Device) -> Device:
        self.session.add(device)
        await self.session.flush()
        await self.session.refresh(device)
        return device

    async def get_by_id(self, device_id: int) -> Device | None:
        result = await self.session.execute(
            select(Device)
            .where(Device.id == device_id)
        )
        return result.scalar_one_or_none()

    async def get_by_ip(self, ip_address: str) -> Device | None:
        result = await self.session.execute(
            select(Device)
            .where(Device.ip_address == ip_address)
        )
        return result.scalar_one_or_none()

    async def get_all(self, offset: int = 0, limit: int = 100) -> list[Device]:
        result = await self.session.execute(
            select(Device)
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def exists_by_ip(self, ip_address: str, exclude_id: int | None = None) -> bool:
        query = select(Device.id).where(Device.ip_address == ip_address)
        if exclude_id is not None:
            query = query.where(Device.id != exclude_id)

        return ((await self.session.execute(query))
                .scalar_one_or_none() is not None)

    async def delete(self, device: Device) -> None:
        await self.session.delete(device)
        await self.session.flush()

    async def update(self,device: Device,data: dict[str, Any]) -> Device:
        for key, value in data.items():
            setattr(device, key, value)

        await self.session.flush()
        await self.session.refresh(device)

        return device
