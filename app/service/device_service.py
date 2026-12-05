from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.exception.device_exception import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError
)
from app.model.device import Device
from app.repository.device_repository import DeviceRepository


class DeviceService:

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = DeviceRepository(session)

    async def create_device(self, ip_address: str, description: str | None, poll_interval: int) -> Device:
        async with self.session.begin():
            if await self.repository.exists_by_ip(ip_address):
                raise DeviceAlreadyExistsError(f"Device with IP {ip_address} already exists")

            device = Device(
                ip_address=ip_address,
                description=description,
                poll_interval=poll_interval
            )

            return await self.repository.create(device)

    async def get_device(self, device_uuid: UUID) -> Device:
        async with self.session.begin():
            device = await self.repository.get_by_uuid(device_uuid)

            if device is None:
                raise DeviceNotFoundError(f"Device with UUID {device_uuid} not found")

            return device

    async def get_devices(self, offset: int = 0, limit: int = 100) -> list[Device]:
        return await self.repository.get_all(offset, limit)

    async def delete_device(self, device_uuid: UUID) -> None:
        async with self.session.begin():
            device = await self.repository.get_by_uuid(device_uuid)

            if device is None:
                raise DeviceNotFoundError(f"Device with UUID {device_uuid} not found")

            await self.repository.delete(device)

    async def update_device(self, device_uuid: UUID, data: dict[str, Any]) -> Device:
        async with self.session.begin():
            device = await self.repository.get_by_uuid(device_uuid)

            if device is None:
                raise DeviceNotFoundError(f"Device with UUID {device_uuid} not found")

            new_ip = data.get("ip_address")

            if (
                    new_ip is not None
                    and new_ip != device.ip_address
                    and await self.repository.exists_by_ip(
                new_ip,
                exclude_uuid=device.uuid
            )
            ):
                raise DeviceAlreadyExistsError(f"Device with IP {new_ip} already exists")

            return await self.repository.update(device, data)
