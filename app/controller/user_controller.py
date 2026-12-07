from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_session
from app.schema.user_schema import UserCreate, UserUpdate, UserResponse
from app.service.user_service import UserService
from app.dependency.auth import get_current_user

router = APIRouter(prefix="/users", tags=["Users"], dependencies=[Depends(get_current_user)])


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(data: UserCreate, session: AsyncSession = Depends(get_session)):
    service = UserService(session)

    return await service.create_user(data.model_dump())


@router.get("/", response_model=list[UserResponse])
async def get_users(offset: int = Query(default=0, ge=0), limit: int = Query(default=100, ge=1, le=500),
                    session: AsyncSession = Depends(get_session)):
    service = UserService(session)
    return await service.get_users(offset, limit)


@router.get("/{user_uuid}", response_model=UserResponse)
async def get_user(user_uuid: UUID, session: AsyncSession = Depends(get_session)):
    service = UserService(session)

    return await service.get_user(user_uuid)


@router.patch("/{user_uuid}", response_model=UserResponse)
async def update_user(user_uuid: UUID, data: UserUpdate, session: AsyncSession = Depends(get_session)):
    service = UserService(session)

    return await service.update_user(user_uuid, data.model_dump(exclude_unset=True))


@router.delete("/{user_uuid}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_uuid: UUID, session: AsyncSession = Depends(get_session)):
    service = UserService(session)
    await service.delete_user(user_uuid)
