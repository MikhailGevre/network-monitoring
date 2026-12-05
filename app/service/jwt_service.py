
from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt
from jwt.exceptions import InvalidTokenError

from app.config.setting import settings, application_settings


class JwtService:

    def __init__(self):
        self.secret_key = settings.JWT_SECRET_KEY.get_secret_value()
        self.algorithm = application_settings.jwt.algorithm

    def create_access_token(self, user_uuid: UUID) -> str:
        return self._create_token(
            user_uuid=user_uuid,
            token_type="access",
            expires_delta=timedelta(
                minutes=application_settings.jwt.access_token_expire_minutes
            )
        )

    def create_refresh_token(self, user_uuid: UUID) -> str:
        return self._create_token(
            user_uuid=user_uuid,
            token_type="refresh",
            expires_delta=timedelta(
                days=application_settings.jwt.refresh_token_expire_days
            )
        )

    def _create_token(
            self,
            user_uuid: UUID,
            token_type: str,
            expires_delta: timedelta
    ) -> str:
        now = datetime.now(timezone.utc)

        payload = {
            "sub": str(user_uuid),
            "type": token_type,
            "iat": now,
            "exp": now + expires_delta
        }

        return jwt.encode(
            payload,
            self.secret_key,
            algorithm=self.algorithm
        )

    def decode_token(self, token: str, expected_type: str) -> UUID:
        payload = jwt.decode(
            token,
            self.secret_key,
            algorithms=[self.algorithm],
            options={
                "require": ["sub", "type", "iat", "exp"]
            }
        )

        if payload["type"] != expected_type:
            raise InvalidTokenError("Invalid token type")

        try:
            return UUID(payload["sub"])
        except (ValueError, TypeError, AttributeError) as error:
            raise InvalidTokenError("Invalid token subject") from error

    def decode_access_token(self, token: str) -> UUID:
        return self.decode_token(token, "access")

    def decode_refresh_token(self, token: str) -> UUID:
        return self.decode_token(token, "refresh")