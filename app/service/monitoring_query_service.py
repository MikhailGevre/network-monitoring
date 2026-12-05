
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.exception.device_exception import DeviceNotFoundError
from app.repository.device_repository import DeviceRepository
from app.repository.device_status_history_repository import DeviceStatusHistoryRepository
from app.repository.monitoring_check_repository import MonitoringCheckRepository


class MonitoringQueryService:

    def __init__(self, session: AsyncSession):
        self.device_repository = DeviceRepository(session)
        self.monitoring_check_repository = MonitoringCheckRepository(session)
        self.device_status_history_repository = DeviceStatusHistoryRepository(session)

    async def get_device_checks(self, device_uuid: UUID, offset: int = 0, limit: int = 100):
        device = await self.device_repository.get_by_uuid(device_uuid)

        if device is None:
            raise DeviceNotFoundError(f"Device with UUID {device_uuid} not found")

        return await self.monitoring_check_repository.get_checks_by_device(
            device_uuid=device_uuid,
            offset=offset,
            limit=limit
        )

    async def get_device_status_history(self, device_uuid: UUID, offset: int = 0, limit: int = 100):
        device = await self.device_repository.get_by_uuid(device_uuid)

        if device is None:
            raise DeviceNotFoundError(f"Device with UUID {device_uuid} not found")

        return await self.device_status_history_repository.get_history_by_device(
            device_uuid=device_uuid,
            offset=offset,
            limit=limit
        )