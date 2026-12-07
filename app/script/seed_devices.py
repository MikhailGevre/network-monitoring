import asyncio
import traceback
from typing import Any

from sqlalchemy import select

from app.database.session import async_session_maker, engine
from app.exception.device_exception import DeviceAlreadyExistsError
from app.exception.terminal_exception import TerminalAlreadyExistsError
from app.model.device import Device
from app.service.device_service import DeviceService
from app.service.terminal_service import TerminalService


TEST_DEVICES: list[dict[str, Any]] = [
    {"ip_address": "8.8.8.8", "description": "Google DNS", "poll_interval": 30},
    {"ip_address": "1.1.1.1", "description": "Cloudflare DNS", "poll_interval": 30},
    {"ip_address": "127.0.0.1", "description": "Localhost", "poll_interval": 30},
    {"ip_address": "10.255.255.1", "description": "Unreachable host (DOWN)", "poll_interval": 30},
    {"ip_address": "192.0.2.1", "description": "TEST-NET-1 RFC5737 (DOWN)", "poll_interval": 30},
]

TEST_TERMINALS: list[dict[str, Any]] = [
    {"mac": "00:1A:2B:3C:4D:01", "model": "Cisco Catalyst 2960"},
    {"mac": "00:1A:2B:3C:4D:02", "model": "MikroTik hEX"},
    {"mac": "00:1A:2B:3C:4D:03", "model": "TP-Link Archer C7"},
    {"mac": "00:1A:2B:3C:4D:04", "model": "D-Link DGS-1210-28"},
    {"mac": "00:1A:2B:3C:4D:05", "model": "Huawei AR1200"},
]


async def seed_devices() -> list[Device]:
    print("Начало создания тестовых устройств...")
    created_devices: list[Device] = []

    async with async_session_maker() as session:
        device_service = DeviceService(session)

        for device_data in TEST_DEVICES:
            try:
                device = await device_service.create_device(
                    ip_address=device_data["ip_address"],
                    description=device_data["description"],
                    poll_interval=device_data["poll_interval"],
                )
                await session.commit()
                created_devices.append(device)
                print(f"  [OK] Создано устройство: {device.ip_address} (UUID: {device.uuid})")
            except DeviceAlreadyExistsError:
                await session.rollback()
                existing = await _find_device_by_ip(session, device_data["ip_address"])
                if existing is not None:
                    created_devices.append(existing)
                    print(f"  [INFO] Устройство {device_data['ip_address']} уже существует. Используем его.")
            except Exception as e:
                print(f"  [ERROR] Ошибка при создании {device_data['ip_address']}: {e}")
                traceback.print_exc()
                await session.rollback()

    print(f"Всего создано/найдено устройств: {len(created_devices)}\n")
    return created_devices


async def _find_device_by_ip(session, ip_address: str) -> Device | None:
    result = await session.execute(
        select(Device).where(Device.ip_address == ip_address)
    )
    return result.scalar_one_or_none()


async def seed_terminals(devices: list[Device]) -> None:
    if not devices:
        print("Нет устройств для привязки терминалов. Пропускаем.")
        return

    print("Начало создания тестовых терминалов...")

    async with async_session_maker() as session:
        terminal_service = TerminalService(session)

        for i, terminal_data in enumerate(TEST_TERMINALS):
            device = devices[i % len(devices)]
            try:
                terminal = await terminal_service.create_terminal(
                    device_uuid=device.uuid,
                    mac=terminal_data["mac"],
                    model=terminal_data["model"],
                )
                await session.commit()
                print(f"  [OK] Создан терминал: {terminal.mac} -> {device.ip_address}")
            except TerminalAlreadyExistsError:
                print(f"  [INFO] Терминал {terminal_data['mac']} уже существует. Пропускаем.")
                await session.rollback()
            except Exception as e:
                print(f"  [ERROR] Ошибка при создании терминала {terminal_data['mac']}: {e}")
                traceback.print_exc()
                await session.rollback()

    print("Создание терминалов завершено.\n")


async def main() -> None:
    print("=" * 60)
    print("Seed-скрипт: создание тестовых устройств и терминалов")
    print("=" * 60)

    devices = await seed_devices()
    await seed_terminals(devices)

    print("=" * 60)
    print("Seed-скрипт завершил работу.")
    print("Через 30-60 секунд проверьте:")
    print("  - GET /devices/{uuid}/history")
    print("  - GET /devices/{uuid}/statistics")
    print("  - GET /events")
    print("=" * 60)

    await engine.dispose()
    print("Соединение с базой данных закрыто.")


if __name__ == "__main__":
    asyncio.run(main())