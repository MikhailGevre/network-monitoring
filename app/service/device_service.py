from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.exception.device_exception import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError, DeviceBatchValidationError
)
from app.model.device import Device
from app.model.device_status import DeviceStatus
from app.repository.device_repository import DeviceRepository


class DeviceService:

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = DeviceRepository(session)

    async def create_device(self, ip_address: str, description: str | None, poll_interval: int) -> Device:

        if await self.repository.exists_by_ip(ip_address):
            raise DeviceAlreadyExistsError(f"Device with IP {ip_address} already exists")

        device = Device(ip_address=ip_address, description=description, poll_interval=poll_interval)

        return await self.repository.create(device)

    async def create_devices_batch(self, devices_data: list[dict]) -> list[Device]:
        ip_addresses = [d["ip_address"] for d in devices_data]
        if len(ip_addresses) != len(set(ip_addresses)):
            raise DeviceBatchValidationError("Duplicate IP addresses within the batch")

        for ip in ip_addresses:
            if await self.repository.exists_by_ip(ip):
                raise DeviceBatchValidationError(f"Device with IP {ip} already exists")

        created_devices = []
        for data in devices_data:
            device = Device(
                ip_address=data["ip_address"],
                description=data.get("description"),
                poll_interval=data.get("poll_interval", 30),
            )
            device = await self.repository.create(device)
            created_devices.append(device)

        return created_devices

    async def get_device(self, device_uuid: UUID) -> Device:

        device = await self.repository.get_by_uuid(device_uuid)

        if device is None:
            raise DeviceNotFoundError(f"Device with UUID {device_uuid} not found")

        return device

    async def get_devices(
            self,
            offset: int = 0,
            limit: int = 100,
            status_filter: DeviceStatus | None = None,
            search: str | None = None,
    ) -> list[Device]:
        return await self.repository.get_all(offset=offset, limit=limit, status_filter=status_filter, search=search, )

    async def delete_device(self, device_uuid: UUID) -> None:

        device = await self.repository.get_by_uuid(device_uuid)

        if device is None:
            raise DeviceNotFoundError(f"Device with UUID {device_uuid} not found")

        await self.repository.delete(device)

    async def update_device(self, device_uuid: UUID, data: dict[str, Any]) -> Device:

        device = await self.repository.get_by_uuid(device_uuid)

        if device is None:
            raise DeviceNotFoundError(f"Device with UUID {device_uuid} not found")

        new_ip = data.get("ip_address")

        if (new_ip is not None
                and new_ip != device.ip_address
                and await self.repository.exists_by_ip(
                    new_ip,
                    exclude_uuid=device.uuid
                )
        ):
            raise DeviceAlreadyExistsError(f"Device with IP {new_ip} already exists")

        return await self.repository.update(device, data)
