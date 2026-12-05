from uuid import UUID

from pwdlib import PasswordHash
from sqlalchemy.ext.asyncio import AsyncSession

from app.exception.user_exception import (
    UserAlreadyExistsError,
    UserNotFoundError
)
from app.model.user import User
from app.repository.user_repository import UserRepository


class UserService:
    password_hash = PasswordHash.recommended()

    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repository = UserRepository(session)

    async def create_user(self, data: dict) -> User:
        async with self.session.begin():
            if await self.user_repository.exists_by_login(data["login"]):
                raise UserAlreadyExistsError()

            user = User(
                login=data["login"],
                password_hash=self.password_hash.hash(data["password"]),
                fio=data["fio"]
            )

            user = await self.user_repository.create(user)
            return user

    async def get_user(self, user_uuid: UUID) -> User:
        user = await self.user_repository.get_by_uuid(user_uuid)

        if user is None:
            raise UserNotFoundError()

        return user

    async def get_users(self, offset: int = 0, limit: int = 100) -> list[User]:
        return await self.user_repository.get_all(offset, limit)

    async def update_user(self, user_uuid: UUID, data: dict) -> User:
        async with self.session.begin():
            user = await self.get_user(user_uuid)

            update_data = {}

            if data.get("login") is not None:
                if await self.user_repository.exists_by_login(data["login"], exclude_uuid=user_uuid):
                    raise UserAlreadyExistsError()

                update_data["login"] = data["login"]

            if data.get("fio") is not None:
                update_data["fio"] = data["fio"]

            if data.get("password") is not None:
                update_data["password_hash"] = self.password_hash.hash(data["password"])

            if update_data:
                user = await self.user_repository.update(user, update_data)

            return user

    async def delete_user(self, user_uuid: UUID) -> None:
        async with self.session.begin():
            user = await self.get_user(user_uuid)

            await self.user_repository.delete(user)
