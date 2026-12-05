
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config.setting import application_settings
from app.controller.device_controller import router as device_router
from app.controller.user_controller import router as user_router
from app.controller.auth_controller import router as auth_router
from app.database.session import create_session_factory
from app.exception.exception_handler import register_exception_handlers
from app.service.monitoring_scheduler import MonitoringScheduler


@asynccontextmanager
async def lifespan(apps: FastAPI):
    engine, session_factory = create_session_factory()

    apps.state.session_factory = session_factory

    scheduler = MonitoringScheduler(
        session_factory=session_factory,
        ping_settings=application_settings.monitoring.ping,
        concurrency=application_settings.monitoring.concurrency
    )

    scheduler_task = asyncio.create_task(scheduler.run())

    try:
        yield
    finally:
        scheduler_task.cancel()
        await asyncio.gather(scheduler_task, return_exceptions=True)
        await engine.dispose()


app = FastAPI(
    title="Network Monitoring API",
    description="API for network device monitoring",
    version="1.0.0",
    lifespan=lifespan
)

register_exception_handlers(app)

app.include_router(device_router)
app.include_router(user_router)
app.include_router(auth_router)