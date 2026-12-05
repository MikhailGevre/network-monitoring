
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_session
from app.dependency.auth import get_current_user
from app.schema.device_schema import DeviceCreate, DeviceResponse, DeviceUpdate
from app.schema.monitoring_schema import MonitoringCheckResponse, DeviceStatusHistoryResponse
from app.service.device_service import DeviceService
from app.service.monitoring_query_service import MonitoringQueryService


router = APIRouter(prefix="/devices", tags=["Devices"], dependencies=[Depends(get_current_user)])


@router.post("/", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
async def create_device(request: DeviceCreate, session: AsyncSession = Depends(get_session)):
    service = DeviceService(session)
    return await service.create_device(request.ip_address, request.description, request.poll_interval)


@router.get("/{device_uuid}", response_model=DeviceResponse)
async def get_device(device_uuid: UUID, session: AsyncSession = Depends(get_session)):
    service = DeviceService(session)
    return await service.get_device(device_uuid)


@router.get("/", response_model=list[DeviceResponse])
async def get_devices(offset: int = 0, limit: int = 100, session: AsyncSession = Depends(get_session)):
    service = DeviceService(session)
    return await service.get_devices(offset, limit)


@router.delete("/{device_uuid}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_device(device_uuid: UUID, session: AsyncSession = Depends(get_session)):
    service = DeviceService(session)
    await service.delete_device(device_uuid)


@router.patch("/{device_uuid}", response_model=DeviceResponse)
async def update_device(device_uuid: UUID, request: DeviceUpdate, session: AsyncSession = Depends(get_session)):
    service = DeviceService(session)
    data = request.model_dump(exclude_unset=True)
    return await service.update_device(device_uuid, data)


@router.get("/{device_uuid}/history", response_model=list[DeviceStatusHistoryResponse])
async def get_device_status_history(device_uuid: UUID, offset: int = 0, limit: int = 100, session: AsyncSession = Depends(get_session)):
    if offset < 0 or limit < 1 or limit > 1000:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid pagination parameters")

    service = MonitoringQueryService(session)
    return await service.get_device_status_history(device_uuid=device_uuid, offset=offset, limit=limit)


@router.get("/{device_uuid}/checks", response_model=list[MonitoringCheckResponse])
async def get_device_checks(device_uuid: UUID, offset: int = 0, limit: int = 100, session: AsyncSession = Depends(get_session)):
    if offset < 0 or limit < 1 or limit > 1000:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid pagination parameters")

    service = MonitoringQueryService(session)
    return await service.get_device_checks(device_uuid=device_uuid, offset=offset, limit=limit)