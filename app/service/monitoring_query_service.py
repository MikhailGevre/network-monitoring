from datetime import datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.model import MonitoringCheck, DeviceStatusHistory
from app.model.device_status import DeviceStatus
from app.repository.device_repository import DeviceRepository
from app.repository.device_status_history_repository import DeviceStatusHistoryRepository
from app.repository.monitoring_check_repository import MonitoringCheckRepository


class MonitoringQueryService:

    def __init__(self, session: AsyncSession):
        self.device_repository = DeviceRepository(session)
        self.monitoring_check_repository = MonitoringCheckRepository(session)
        self.device_status_history_repository = DeviceStatusHistoryRepository(session)

    async def get_device_checks(self, device_uuid: UUID, date_from: datetime | None = None,
                                date_to: datetime | None = None,
                                offset: int = 0,
                                limit: int = 100, ) -> list[MonitoringCheck]:
        return await self.monitoring_check_repository.get_by_device(
            device_uuid=device_uuid,
            date_from=date_from,
            date_to=date_to,
            offset=offset,
            limit=limit,
        )

    async def get_events(self, device_uuid: UUID | None = None, status_filter: DeviceStatus | None = None,
                         offset: int = 0,
                         limit: int = 100,
                         ) -> list[DeviceStatusHistory]:
        return await self.device_status_history_repository.get_events(
            device_uuid=device_uuid,
            status_filter=status_filter,
            offset=offset,
            limit=limit,
        )

    async def get_device_statistics(self,device_uuid: UUID,hours: int = 24,) -> dict:
        return await self.monitoring_check_repository.get_statistics(device_uuid=device_uuid,hours=hours,)
