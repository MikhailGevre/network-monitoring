from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.controller.device_controller import router
from app.database.session import create_session_factory


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine, session_factory = create_session_factory()

    app.state.session_factory = session_factory

    try:
        yield
    finally:
        await engine.dispose()


app = FastAPI(
    title="Network Monitoring API",
    description="API for network device monitoring",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(router)