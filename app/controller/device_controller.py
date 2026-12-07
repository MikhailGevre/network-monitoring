from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_session
from app.dependency.auth import get_current_user
from app.model.device_status import DeviceStatus
from app.schema.device_schema import DeviceCreate, DeviceResponse, DeviceUpdate, DeviceBatchCreate
from app.schema.monitoring_schema import MonitoringCheckResponse, DeviceStatisticsResponse
from app.service.device_service import DeviceService
from app.service.monitoring_query_service import MonitoringQueryService

router = APIRouter(prefix="/devices", tags=["Devices"], dependencies=[Depends(get_current_user)])


@router.post("/", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
async def create_device(request: DeviceCreate, session: AsyncSession = Depends(get_session)):
    service = DeviceService(session)
    return await service.create_device(request.ip_address, request.description, request.poll_interval)

@router.post("/batch", response_model=list[DeviceResponse], status_code=status.HTTP_201_CREATED)
async def create_devices_batch(request: DeviceBatchCreate,session: AsyncSession = Depends(get_session),):
    service = DeviceService(session)
    return await service.create_devices_batch([d.model_dump() for d in request.devices])


@router.get("/", response_model=list[DeviceResponse])
async def get_devices(
        status_filter: DeviceStatus | None = Query(default=None, alias="status"),
        search: str | None = Query(default=None, max_length=100),
        offset: int = Query(default=0, ge=0),
        limit: int = Query(default=100, ge=1, le=1000),
        session: AsyncSession = Depends(get_session),
):
    service = DeviceService(session)
    return await service.get_devices(
        offset=offset,
        limit=limit,
        status_filter=status_filter,
        search=search,
    )


@router.get("/{device_uuid}", response_model=DeviceResponse)
async def get_device(device_uuid: UUID, session: AsyncSession = Depends(get_session)):
    service = DeviceService(session)
    return await service.get_device(device_uuid)


@router.patch("/{device_uuid}", response_model=DeviceResponse)
async def update_device(device_uuid: UUID, request: DeviceUpdate, session: AsyncSession = Depends(get_session), ):
    service = DeviceService(session)
    data = request.model_dump(exclude_unset=True)
    return await service.update_device(device_uuid, data)


@router.delete("/{device_uuid}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_device(device_uuid: UUID, session: AsyncSession = Depends(get_session)):
    service = DeviceService(session)
    await service.delete_device(device_uuid)


@router.get("/{device_uuid}/history", response_model=list[MonitoringCheckResponse])
async def get_device_history(
        device_uuid: UUID,
        date_from: datetime | None = Query(default=None),
        date_to: datetime | None = Query(default=None),
        offset: int = Query(default=0, ge=0),
        limit: int = Query(default=100, ge=1, le=1000),
        session: AsyncSession = Depends(get_session),
):
    service = MonitoringQueryService(session)
    return await service.get_device_checks(
        device_uuid=device_uuid,
        date_from=date_from,
        date_to=date_to,
        offset=offset,
        limit=limit,
    )


@router.get("/{device_uuid}/statistics", response_model=DeviceStatisticsResponse)
async def get_device_statistics(
        device_uuid: UUID,
        hours: int = Query(default=24, ge=1, le=168),
        session: AsyncSession = Depends(get_session),
):
    service = MonitoringQueryService(session)
    return await service.get_device_statistics(device_uuid=device_uuid, hours=hours)
