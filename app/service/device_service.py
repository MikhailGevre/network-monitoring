from sqlalchemy.ext.asyncio import AsyncSession

from app.exception.device_exception import DeviceAlreadyExistsError, DeviceNotFoundError
from app.model.device import Device
from app.repository.device_repository import DeviceRepository
from typing import Any


class DeviceService:

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = DeviceRepository(session)

    async def create_device(self, name: str, ip_address: str) -> Device:
        async with self.session.begin():
            if await self.repository.exists_by_ip(ip_address):
                raise DeviceAlreadyExistsError(f"Device with IP {ip_address} already exists")

            device = Device(name=name, ip_address=ip_address)

            return await self.repository.create(device)

    async def get_device(self, device_id: int) -> Device:
        async with self.session.begin():
            device = await self.repository.get_by_id(device_id)

            if device is None:
                raise DeviceNotFoundError(f"Device with ID {device_id} not found")

            return device

    async def get_devices(self, offset: int = 0, limit: int = 100) -> list[Device]:
        return await self.repository.get_all(offset, limit)

    async def delete_device(self, device_id: int) -> None:
        async with self.session.begin():
            device = await self.repository.get_by_id(device_id)

            if device is None:
                raise DeviceNotFoundError(f"Device with ID {device_id} not found")

            await self.repository.delete(device)

    async def update_device(self,device_id: int,data: dict[str, Any]) -> Device:
        async with self.session.begin():
            device = await self.repository.get_by_id(device_id)

            if not device:
                raise DeviceNotFoundError(f"Device with id {device_id} not found")

            new_ip = data.get("ip_address")

            if new_ip and await self.repository.exists_by_ip(new_ip,exclude_id=device.id):
                raise DeviceAlreadyExistsError(f"Device with IP {new_ip} already exists")

            updated_device = await self.repository.update(device, data)
            return updated_device
