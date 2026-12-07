from typing import Any, AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config.setting import application_settings, settings


def create_session_factory():
    pool = application_settings.database.pool

    engine = create_async_engine(
        settings.database_url,
        echo=pool.echo,
        pool_size=pool.size,
        max_overflow=pool.max_overflow,
    )

    session_factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    return engine, session_factory


engine, async_session_maker = create_session_factory()


async def get_session() -> AsyncGenerator[AsyncSession | Any, Any]:
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()