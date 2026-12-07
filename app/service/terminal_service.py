from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.exception.device_exception import DeviceNotFoundError
from app.exception.terminal_exception import TerminalAlreadyExistsError, TerminalNotFoundError, \
    TerminalBatchValidationError
from app.model.terminal import Terminal
from app.repository.device_repository import DeviceRepository
from app.repository.terminal_repository import TerminalRepository


class TerminalService:

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = TerminalRepository(session)
        self.device_repository = DeviceRepository(session)

    async def create_terminal(self, device_uuid: UUID, mac: str, model: str) -> Terminal:
        device = await self.device_repository.get_by_uuid(device_uuid)
        if device is None:
            raise DeviceNotFoundError(f"Device with UUID {device_uuid} not found")

        if await self.repository.exists_by_mac(mac):
            raise TerminalAlreadyExistsError(f"Terminal with MAC {mac} already exists")

        terminal = Terminal(
            device_uuid=device_uuid,
            mac=mac,
            model=model,
        )

        return await self.repository.create(terminal)

    async def create_terminals_batch(self, terminals_data: list[dict]) -> list[Terminal]:
        mac_addresses = [t["mac"] for t in terminals_data]
        if len(mac_addresses) != len(set(mac_addresses)):
            raise TerminalBatchValidationError("Duplicate MAC addresses within the batch")

        device_uuids = {t["device_uuid"] for t in terminals_data}
        for device_uuid in device_uuids:
            device = await self.device_repository.get_by_uuid(device_uuid)
            if device is None:
                raise TerminalBatchValidationError(f"Device with UUID {device_uuid} not found")

        for mac in mac_addresses:
            if await self.repository.exists_by_mac(mac):
                raise TerminalBatchValidationError(f"Terminal with MAC {mac} already exists")

        created_terminals = []
        for data in terminals_data:
            terminal = Terminal(
                device_uuid=data["device_uuid"],
                mac=data["mac"],
                model=data["model"],
            )
            terminal = await self.repository.create(terminal)
            created_terminals.append(terminal)

        return created_terminals

    async def get_terminal(self, terminal_uuid: UUID) -> Terminal:
        terminal = await self.repository.get_by_uuid(terminal_uuid)

        if terminal is None:
            raise TerminalNotFoundError(f"Terminal with UUID {terminal_uuid} not found")

        return terminal

    async def get_terminals(self, offset: int = 0, limit: int = 100) -> list[Terminal]:
        return await self.repository.get_all(offset, limit)

    async def get_terminals_by_device(self, device_uuid: UUID, offset: int = 0, limit: int = 100) -> list[Terminal]:
        return await self.repository.get_by_device(device_uuid, offset, limit)

    async def delete_terminal(self, terminal_uuid: UUID) -> None:
        terminal = await self.repository.get_by_uuid(terminal_uuid)

        if terminal is None:
            raise TerminalNotFoundError(f"Terminal with UUID {terminal_uuid} not found")

        await self.repository.delete(terminal)

    async def update_terminal(self, terminal_uuid: UUID, data: dict[str, Any]) -> Terminal:
        terminal = await self.repository.get_by_uuid(terminal_uuid)

        if terminal is None:
            raise TerminalNotFoundError(f"Terminal with UUID {terminal_uuid} not found")

        new_mac = data.get("mac")

        if (
                new_mac is not None
                and new_mac != terminal.mac
                and await self.repository.exists_by_mac(new_mac, exclude_uuid=terminal.uuid)
        ):
            raise TerminalAlreadyExistsError(f"Terminal with MAC {new_mac} already exists")

        return await self.repository.update(terminal, data)
