from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.functions import func

from app.model.device_status import DeviceStatus
from app.model.monitoring_check import MonitoringCheck


class MonitoringCheckRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save_check(self, device_uuid: UUID, status, response_time: float | None, ) -> MonitoringCheck:
        check = MonitoringCheck(
            device_uuid=device_uuid,
            status=status,
            response_time=response_time,
        )
        self.session.add(check)
        await self.session.flush()
        await self.session.refresh(check)
        return check

    async def get_by_device(
            self,
            device_uuid: UUID,
            date_from: datetime | None = None,
            date_to: datetime | None = None,
            offset: int = 0,
            limit: int = 100,
    ) -> list[MonitoringCheck]:
        stmt = (
            select(MonitoringCheck)
            .where(MonitoringCheck.device_uuid == device_uuid)
        )

        if date_from is not None:
            stmt = stmt.where(MonitoringCheck.checked_at >= date_from)

        if date_to is not None:
            stmt = stmt.where(MonitoringCheck.checked_at <= date_to)

        stmt = (
            stmt
            .order_by(MonitoringCheck.checked_at.desc())
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_statistics(self, device_uuid: UUID, hours: int = 24, ) -> dict:
        time_threshold = datetime.now(timezone.utc) - timedelta(hours=hours)

        stmt = (
            select(
                func.count(MonitoringCheck.uuid).label("checks"),
                func.count(MonitoringCheck.uuid)
                .filter(MonitoringCheck.status == DeviceStatus.UP)
                .label("successful_checks"),
                func.count(MonitoringCheck.uuid)
                .filter(MonitoringCheck.status == DeviceStatus.DOWN)
                .label("failed_checks"),
                func.avg(MonitoringCheck.response_time)
                .filter(MonitoringCheck.status == DeviceStatus.UP)
                .label("avg_response_time"),
            )
            .where(MonitoringCheck.device_uuid == device_uuid)
            .where(MonitoringCheck.checked_at >= time_threshold)
        )

        result = await self.session.execute(stmt)
        row = result.one()

        checks = row.checks or 0
        successful_checks = row.successful_checks or 0
        failed_checks = row.failed_checks or 0
        avg_response_time = row.avg_response_time

        availability = (successful_checks / checks * 100) if checks > 0 else 0.0

        return {
            "availability": round(availability, 2),
            "checks": checks,
            "successful_checks": successful_checks,
            "failed_checks": failed_checks,
            "avg_response_time": round(avg_response_time, 2) if avg_response_time is not None else None,
        }
