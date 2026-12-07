from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_session
from app.dependency.auth import get_current_user
from app.schema.terminal_schema import TerminalCreate, TerminalResponse, TerminalUpdate, TerminalBatchCreate
from app.service.terminal_service import TerminalService

router = APIRouter(tags=["Terminals"], dependencies=[Depends(get_current_user)])


@router.post("/terminals", response_model=TerminalResponse, status_code=status.HTTP_201_CREATED)
async def create_terminal(request: TerminalCreate, session: AsyncSession = Depends(get_session)):
    service = TerminalService(session)
    return await service.create_terminal(request.device_uuid, request.mac, request.model)


@router.post("/terminals/batch", response_model=list[TerminalResponse], status_code=status.HTTP_201_CREATED, )
async def create_terminals_batch(request: TerminalBatchCreate, session: AsyncSession = Depends(get_session), ):
    service = TerminalService(session)
    return await service.create_terminals_batch([t.model_dump() for t in request.terminals])

@router.get("/terminals", response_model=list[TerminalResponse])
async def get_terminals(
        offset: int = Query(default=0, ge=0),
        limit: int = Query(default=100, ge=1, le=1000),
        session: AsyncSession = Depends(get_session),
):
    service = TerminalService(session)
    return await service.get_terminals(offset=offset, limit=limit)


@router.get("/terminals/{terminal_uuid}", response_model=TerminalResponse)
async def get_terminal(terminal_uuid: UUID, session: AsyncSession = Depends(get_session)):
    service = TerminalService(session)
    return await service.get_terminal(terminal_uuid)


@router.patch("/terminals/{terminal_uuid}", response_model=TerminalResponse)
async def update_terminal(
        terminal_uuid: UUID,
        request: TerminalUpdate,
        session: AsyncSession = Depends(get_session),
):
    service = TerminalService(session)
    data = request.model_dump(exclude_unset=True)
    return await service.update_terminal(terminal_uuid, data)


@router.delete("/terminals/{terminal_uuid}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_terminal(terminal_uuid: UUID, session: AsyncSession = Depends(get_session)):
    service = TerminalService(session)
    await service.delete_terminal(terminal_uuid)


@router.get("/devices/{device_uuid}/terminals", response_model=list[TerminalResponse])
async def get_device_terminals(
        device_uuid: UUID,
        offset: int = Query(default=0, ge=0),
        limit: int = Query(default=100, ge=1, le=1000),
        session: AsyncSession = Depends(get_session),
):
    service = TerminalService(session)
    return await service.get_terminals_by_device(device_uuid=device_uuid, offset=offset, limit=limit)
