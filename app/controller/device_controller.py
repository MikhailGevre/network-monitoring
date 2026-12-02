from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_session
from app.schema.device_schema import DeviceCreate, DeviceResponse, DeviceUpdate
from app.service.device_service import DeviceService

router = APIRouter(prefix="/devices", tags=["Devices"])


@router.post("/", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
async def create_device(request: DeviceCreate, session: AsyncSession = Depends(get_session)):
    service = DeviceService(session)

    return await service.create_device(request.name, request.ip_address)


@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device(device_id: int, session: AsyncSession = Depends(get_session)):
    service = DeviceService(session)
    return await service.get_device(device_id)


@router.get("/", response_model=list[DeviceResponse])
async def get_devices(offset: int = 0, limit: int = 100, session: AsyncSession = Depends(get_session)):
    service = DeviceService(session)

    return await service.get_devices(offset, limit)


@router.delete("/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_device(device_id: int, session: AsyncSession = Depends(get_session)):
    service = DeviceService(session)
    await service.delete_device(device_id)


@router.patch("/{device_id}", response_model=DeviceResponse)
async def update_device(device_id: int, request: DeviceUpdate, session: AsyncSession = Depends(get_session)):
    service = DeviceService(session)

    data = request.model_dump(exclude_unset=True)

    return await service.update_device(device_id, data)
