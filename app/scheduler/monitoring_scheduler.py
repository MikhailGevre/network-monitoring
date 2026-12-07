import asyncio
import logging
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.config.setting import PingSettings
from app.repository.device_repository import DeviceRepository
from app.service.monitoring_service import MonitoringService
from app.service.ping_service import PingService

logger = logging.getLogger(__name__)

class MonitoringScheduler:

    def __init__(self, session_factory: async_sessionmaker[AsyncSession], ping_settings: PingSettings, concurrency: int):
        self.session_factory = session_factory
        self.ping_service = PingService(ping_settings)
        self.semaphore = asyncio.Semaphore(concurrency)
        self.tasks: dict[UUID, asyncio.Task[None]] = {}
        self.next_checks: dict[UUID, float] = {}
        self.intervals: dict[UUID, int] = {}
        self.batch_size = 100

    async def run(self) -> None:
        try:
            while True:
                try:
                    devices = await self._load_devices()
                except Exception:
                    logger.exception("Failed to load devices for monitoring")
                    await asyncio.sleep(1)
                    continue

                current_time = asyncio.get_running_loop().time()
                device_uuids = {device_uuid for device_uuid, _ in devices}

                for device_uuid in list(self.tasks.keys()):
                    if device_uuid not in device_uuids:
                        task = self.tasks.pop(device_uuid)
                        task.cancel()
                        self.next_checks.pop(device_uuid, None)
                        self.intervals.pop(device_uuid, None)
                        logger.info("Monitoring cancelled for device %s", device_uuid)

                completed_tasks = []
                for device_uuid, task in list(self.tasks.items()):
                    if task.done():
                        completed_tasks.append(self.tasks.pop(device_uuid))

                if completed_tasks:
                    await asyncio.gather(*completed_tasks, return_exceptions=True)

                for device_uuid, interval in devices:
                    if self.intervals.get(device_uuid) != interval:
                        self.intervals[device_uuid] = interval
                        self.next_checks[device_uuid] = current_time
                for device_uuid, interval in devices:
                    if device_uuid in self.tasks:
                        continue

                    if current_time < self.next_checks.get(device_uuid, current_time):
                        continue

                    self.tasks[device_uuid] = asyncio.create_task(
                        self._check_device(device_uuid)
                    )

                await asyncio.sleep(1)

        finally:
            tasks = list(self.tasks.values())
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            self.tasks.clear()

    async def _load_devices(self) -> list[tuple[UUID, int]]:
        devices_data = []
        offset = 0

        async with self.session_factory() as session:
            repository = DeviceRepository(session)

            while True:
                devices = await repository.get_monitoring_devices(offset=offset, limit=self.batch_size)

                devices_data.extend(
                    (device.uuid, device.poll_interval)
                    for device in devices
                )

                if len(devices) < self.batch_size:
                    break

                offset += self.batch_size

        return devices_data

    async def _check_device(self, device_uuid: UUID) -> None:
        try:
            async with self.semaphore:
                async with self.session_factory() as session:
                    repository = DeviceRepository(session)
                    device = await repository.get_by_uuid(device_uuid)

                    if device is None:
                        return
                    if not device.is_monitoring:
                        return

                    monitoring_service = MonitoringService(
                        session=session,
                        ping_service=self.ping_service
                    )

                    await monitoring_service.check_device(device)

        except asyncio.CancelledError:
            logger.info("Monitoring task for device %s was cancelled", device_uuid)
            raise

        except Exception:
            logger.exception("Monitoring check failed for device %s", device_uuid)

        finally:
            interval = self.intervals.get(device_uuid)
            if interval is not None:
                loop = asyncio.get_running_loop()
                self.next_checks[device_uuid] = loop.time() + interval