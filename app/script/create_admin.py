import asyncio
import sys
import traceback

from app.config.setting import settings
from app.database.session import async_session_maker, engine
from app.exception.user_exception import UserAlreadyExistsError
from app.service.user_service import UserService


async def create_initial_admin() -> None:
    if not settings.INIT_ADMIN_LOGIN or not settings.INIT_ADMIN_PASSWORD:
        print("ОШИБКА: Переменные INIT_ADMIN_LOGIN или INIT_ADMIN_PASSWORD не заданы в файле .env!")
        sys.exit(1)

    print(f"Попытка создания администратора: {settings.INIT_ADMIN_LOGIN}...")

    async with async_session_maker() as session:
        service = UserService(session)
        try:
            user = await service.create_user({
                "login": settings.INIT_ADMIN_LOGIN,
                "password": settings.INIT_ADMIN_PASSWORD,
                "fio": settings.INIT_ADMIN_FIO,
            })

            await session.commit()

            print(f"Администратор успешно создан: {user.login} (UUID: {user.uuid})")

        except UserAlreadyExistsError:
            print(f"Администратор с логином '{settings.INIT_ADMIN_LOGIN}' уже существует. Пропускаем.")
        except Exception as e:
            print(f"Неожиданная ошибка при создании администратора:")
            traceback.print_exc()  # Выведет полный стек ошибки, чтобы мы точно знали, что случилось

    await engine.dispose()
    print("Соединение с базой данных закрыто.")


if __name__ == "__main__":
    asyncio.run(create_initial_admin())