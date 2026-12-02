from fastapi import Request
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession
)

from app.config.setting import ApplicationSettings


def create_session_factory():
    engine = create_async_engine(
        ApplicationSettings.database_url,
        echo=ApplicationSettings.database.pool.echo,
        pool_size=ApplicationSettings.database.pool.size,
        max_overflow=ApplicationSettings.database.pool.max_overflow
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