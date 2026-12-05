
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError

from app.model.user import User
from app.repository.user_repository import UserRepository
from app.service.jwt_service import JwtService


bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
        request: Request,
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)
) -> User:

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing authentication token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise unauthorized

    try:
        user_uuid = JwtService().decode_access_token(credentials.credentials)
    except InvalidTokenError:
        raise unauthorized

    session_factory = request.app.state.session_factory

    async with session_factory() as session:
        user = await UserRepository(session).get_by_uuid(user_uuid)

    if user is None:
        raise unauthorized

    return user