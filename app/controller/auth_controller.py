
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_session
from app.dependency.auth import get_current_user
from app.exception.auth_exception import (
    InvalidCredentialsError,
    InvalidRefreshTokenError
)
from app.model.user import User
from app.schema.auth_schema import (
    LoginRequest,
    RefreshRequest,
    TokenResponse
)
from app.schema.user_schema import UserResponse
from app.service.auth_service import AuthService


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest,session: AsyncSession = Depends(get_session)):
    service = AuthService(session)

    try:
        return await service.login(data.login, data.password)
    except InvalidCredentialsError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid login or password",
            headers={"WWW-Authenticate": "Bearer"}
        )


@router.post("/refresh", response_model=TokenResponse)
async def refresh(data: RefreshRequest,session: AsyncSession = Depends(get_session)):
    service = AuthService(session)

    try:
        return await service.refresh(data.refresh_token)
    except InvalidRefreshTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
            headers={"WWW-Authenticate": "Bearer"}
        )


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user