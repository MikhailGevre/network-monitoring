from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.model.user import User
from typing import Any


class UserRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, user: User) -> User:
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def get_by_uuid(self, user_uuid: UUID) -> User | None:
        result = await self.session.execute(
            select(User).where(User.uuid == user_uuid)
        )
        return result.scalar_one_or_none()

    async def get_by_login(self, login: str) -> User | None:
        result = await self.session.execute(
            select(User).where(User.login == login)
        )
        return result.scalar_one_or_none()

    async def get_all(self, offset: int = 0, limit: int = 100) -> list[User]:
        result = await self.session.execute(
            select(User)
            .order_by(User.dt_created.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def update(self, user: User, data: dict[str, Any]) -> User:
        for key, value in data.items():
            setattr(user, key, value)

        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def delete(self, user: User) -> None:
        await self.session.delete(user)
        await self.session.flush()

    async def exists_by_login(self, login: str, exclude_uuid: UUID | None = None) -> bool:
        query = (select(User.uuid)
                 .where(User.login == login)
                 )

        if exclude_uuid is not None:
            query = query.where(User.uuid != exclude_uuid)

        result = await self.session.execute(query)
        return result.scalar_one_or_none() is not None