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
            old_status: DeviceStatus | None, new_status: DeviceStatus) -> DeviceStatusHistory:
        history = DeviceStatusHistory(
            device_uuid=device_uuid,
            old_status=old_status.value if old_status else None,
            new_status=new_status.value
        )

        self.session.add(history)
        await self.session.flush()
        await self.session.refresh(history)

        return history

    async def get_history_by_device(self,
                                    device_uuid: UUID,
                                    offset: int = 0, limit: int = 100) -> list[DeviceStatusHistory]:
        result = await self.session.execute(
            select(DeviceStatusHistory)
            .where(DeviceStatusHistory.device_uuid == device_uuid)
            .order_by(
                desc(DeviceStatusHistory.changed_at),
                desc(DeviceStatusHistory.id)
            )
            .offset(offset)
            .limit(limit)
        )

        return list(result.scalars().all())
