from fastapi import Request
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession
)

from app.config.setting import settings, application_settings


def create_session_factory():
    pool = application_settings.database.pool

    engine = create_async_engine(
        settings.database_url,
        echo=pool.echo,
        pool_size=pool.size,
        max_overflow=pool.max_overflow
    )

    session_factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False
    )

    return engine, session_factory


async def get_session(request: Request):
    session_factory = request.app.state.session_factory

    async with session_factory() as session:
        yield session