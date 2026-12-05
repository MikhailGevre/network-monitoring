
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.model.device_status import DeviceStatus
from app.model.monitoring_check import MonitoringCheck


class MonitoringCheckRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save_check(self, device_uuid: UUID, status: DeviceStatus, response_time: float | None) -> MonitoringCheck:
        check = MonitoringCheck(
            device_uuid=device_uuid,
            status=status.value,
            response_time=response_time
        )

        self.session.add(check)
        await self.session.flush()

        return check

    async def get_checks_by_device(self, device_uuid: UUID, offset: int = 0, limit: int = 100) -> list[MonitoringCheck]:
        result = await self.session.execute(
            select(MonitoringCheck)
            .where(MonitoringCheck.device_uuid == device_uuid)
            .order_by(
                MonitoringCheck.checked_at.desc(),
                MonitoringCheck.id.desc()
            )
            .offset(offset)
            .limit(limit)
        )

        return list(result.scalars().all())