from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_session
from app.dependency.auth import get_current_user
from app.model.device_status import DeviceStatus
from app.schema.monitoring_schema import DeviceStatusHistoryResponse
from app.service.monitoring_query_service import MonitoringQueryService


router = APIRouter(prefix="/events", tags=["Events"], dependencies=[Depends(get_current_user)])


@router.get("/", response_model=list[DeviceStatusHistoryResponse])
async def get_events(
        device_uuid: UUID | None = Query(default=None),
        status_filter: DeviceStatus | None = Query(default=None, alias="status"),
        offset: int = Query(default=0, ge=0),
        limit: int = Query(default=100, ge=1, le=1000),
        session: AsyncSession = Depends(get_session),
):
    service = MonitoringQueryService(session)
    return await service.get_events(
        device_uuid=device_uuid,
        status_filter=status_filter,
        offset=offset,
        limit=limit,
    )