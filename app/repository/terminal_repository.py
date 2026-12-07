from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.model.terminal import Terminal


class TerminalRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, terminal: Terminal) -> Terminal:
        self.session.add(terminal)
        await self.session.flush()
        await self.session.refresh(terminal)
        return terminal

    async def get_by_uuid(self, terminal_uuid: UUID) -> Terminal | None:
        result = await self.session.execute(
            select(Terminal).where(Terminal.uuid == terminal_uuid)
        )
        return result.scalar_one_or_none()

    async def get_by_mac(self, mac: str) -> Terminal | None:
        result = await self.session.execute(
            select(Terminal).where(Terminal.mac == mac)
        )
        return result.scalar_one_or_none()

    async def get_all(self, offset: int = 0, limit: int = 100) -> list[Terminal]:
        result = await self.session.execute(
            select(Terminal)
            .order_by(Terminal.dt_created.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_device(self, device_uuid: UUID, offset: int = 0, limit: int = 100) -> list[Terminal]:
        result = await self.session.execute(
            select(Terminal)
            .where(Terminal.device_uuid == device_uuid)
            .order_by(Terminal.dt_created.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def exists_by_mac(self, mac: str, exclude_uuid: UUID | None = None) -> bool:
        query = select(Terminal.uuid).where(Terminal.mac == mac)

        if exclude_uuid is not None:
            query = query.where(Terminal.uuid != exclude_uuid)

        result = await self.session.execute(query)
        return result.scalar_one_or_none() is not None

    async def delete(self, terminal: Terminal) -> None:
        await self.session.delete(terminal)
        await self.session.flush()

    async def update(self, terminal: Terminal, data: dict[str, Any]) -> Terminal:
        for key, value in data.items():
            setattr(terminal, key, value)

        await self.session.flush()
        await self.session.refresh(terminal)

        return terminal