from uuid import UUID

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.model.device_status import DeviceStatus
from app.model.device_status_history import DeviceStatusHistory


class DeviceStatusHistoryRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save_status_change(
            self,
            device_uuid: UUID,
            old_status: DeviceStatus | None,
            new_status: DeviceStatus,
    ) -> DeviceStatusHistory:
        history = DeviceStatusHistory(
            device_uuid=device_uuid,
            old_status=old_status,
            new_status=new_status,
        )

        self.session.add(history)
        await self.session.flush()
        await self.session.refresh(history)

        return history

    async def get_events(
            self,
            device_uuid: UUID | None = None,
            status_filter: DeviceStatus | None = None,
            offset: int = 0,
            limit: int = 100,
    ) -> list[DeviceStatusHistory]:
        stmt = select(DeviceStatusHistory)

        if device_uuid is not None:
            stmt = stmt.where(DeviceStatusHistory.device_uuid == device_uuid)

        if status_filter is not None:
            stmt = stmt.where(DeviceStatusHistory.new_status == status_filter)

        stmt = (
            stmt
            .order_by(desc(DeviceStatusHistory.created_at), desc(DeviceStatusHistory.uuid))
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.execute(stmt)
        return list(result.scalars().all())