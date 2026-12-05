
from uuid import UUID

from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash
from sqlalchemy.ext.asyncio import AsyncSession

from app.exception.auth_exception import (
    InvalidCredentialsError,
    InvalidRefreshTokenError
)
from app.repository.user_repository import UserRepository
from app.service.jwt_service import JwtService


class AuthService:

    password_hash = PasswordHash.recommended()

    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repository = UserRepository(session)
        self.jwt_service = JwtService()

    async def login(self, login: str, password: str) -> dict:
        user = await self.user_repository.get_by_login(login)

        if user is None:
            raise InvalidCredentialsError()

        if not self.password_hash.verify(password, user.password_hash):
            raise InvalidCredentialsError()

        return {
            "access_token": self.jwt_service.create_access_token(user.uuid),
            "refresh_token": self.jwt_service.create_refresh_token(user.uuid),
            "token_type": "bearer"
        }

    async def refresh(self, refresh_token: str) -> dict:
        try:
            user_uuid = self.jwt_service.decode_refresh_token(refresh_token)
        except InvalidTokenError as error:
            raise InvalidRefreshTokenError() from error

        user = await self.user_repository.get_by_uuid(user_uuid)

        if user is None:
            raise InvalidRefreshTokenError()

        return {
            "access_token": self.jwt_service.create_access_token(user.uuid),
            "refresh_token": self.jwt_service.create_refresh_token(user.uuid),
            "token_type": "bearer"
        }