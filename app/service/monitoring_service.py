
from datetime import datetime, timezone

import asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from app.model.device import Device
from app.model.device_status import DeviceStatus
from app.repository.device_repository import DeviceRepository
from app.repository.device_status_history_repository import DeviceStatusHistoryRepository
from app.repository.monitoring_check_repository import MonitoringCheckRepository
from app.service.ping_service import PingService


class MonitoringService:

    def __init__(self, session: AsyncSession, ping_service: PingService):
        self.session = session
        self.ping_service = ping_service

        self.device_repository = DeviceRepository(session)
        self.monitoring_check_repository = MonitoringCheckRepository(session)
        self.device_status_history_repository = DeviceStatusHistoryRepository(session)

    async def check_device(self, device: Device) -> None:
        ping_result = await self.ping_service.ping(device.ip_address)

        status = DeviceStatus.UP if ping_result.is_alive else DeviceStatus.DOWN

        await self.process_check_result(device, status, ping_result.response_time)

    async def process_check_result(self, device: Device, status: DeviceStatus, response_time: float | None) -> None:
        try:
            now = datetime.now(timezone.utc)

            await self.monitoring_check_repository.save_check(
                device_uuid=device.uuid,
                status=status,
                response_time=response_time
            )

            update_data: dict[str, datetime | DeviceStatus] = {"dt_last_poll": now}

            if status == DeviceStatus.UP:
                update_data["dt_last_success"] = now

            if device.status != status:
                old_status = device.status
                update_data["status"] = status

                await self.device_status_history_repository.save_status_change(
                    device_uuid=device.uuid,
                    old_status=old_status,
                    new_status=status
                )

            await self.device_repository.update(device, update_data)

            await self.session.commit()

        except asyncio.CancelledError:
            await self.session.rollback()
            raise

        except Exception:
            await self.session.rollback()
            raise