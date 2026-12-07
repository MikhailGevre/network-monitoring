# Network Monitoring Backend

Backend-сервис системы мониторинга сетевого оборудования и абонентских терминалов.

## Стек технологий

- **Язык:** Python 3.11+
- **Фреймворк:** FastAPI
- **ORM:** SQLAlchemy 2.0 (async)
- **Миграции:** Alembic
- **База данных:** PostgreSQL 15
- **Валидация:** Pydantic v2
- **Авторизация:** JWT (PyJWT)
- **Хеширование паролей:** pwdlib
- **Асинхронность:** asyncio
- **Контейнеризация:** Docker, Docker Compose

## Структура проекта
network-monitoring/<br>
├── app/<br>
│   ├── config/                              # Конфигурация приложения<br>
│   │   └── setting.py<br>
│   ├── database/                            # Подключение к БД, базовый класс<br>
│   │   ├── base.py<br>
│   │   └── session.py<br>
│   ├── dependency/                          # FastAPI-зависимости (auth)<br>
│   │   └── auth.py<br>
│   ├── exception/                           # Пользовательские исключения<br>
│   │   ├── auth_exception.py<br>
│   │   ├── device_exception.py<br>
│   │   ├── terminal_exception.py<br>
│   │   └── user_exception.py<br>
│   ├── model/                               # SQLAlchemy-модели<br>
│   │   ├── device.py<br>
│   │   ├── device_status.py<br>
│   │   ├── device_status_history.py<br>
│   │   ├── monitoring_check.py<br>
│   │   ├── terminal.py<br>
│   │   └── user.py<br>
│   ├── repository/                          # Слой работы с БД<br>
│   │   ├── device_repository.py<br>
│   │   ├── device_status_history_repository.py<br>
│   │   ├── monitoring_check_repository.py<br>
│   │   ├── terminal_repository.py<br>
│   │   └── user_repository.py<br>
│   ├── router/                              # HTTP-роутеры<br>
│   │   ├── auth_router.py<br>
│   │   ├── device_router.py<br>
│   │   ├── event_router.py<br>
│   │   ├── terminal_router.py<br>
│   │   └── user_router.py<br>
│   ├── schema/                              # Pydantic-схемы<br>
│   │   ├── auth_schema.py<br>
│   │   ├── device_schema.py<br>
│   │   ├── monitoring_schema.py<br>
│   │   ├── terminal_schema.py<br>
│   │   └── user_schema.py<br>
│   ├── scripts/                             # Служебные скрипты<br>
│   │   ├── create_admin.py                  # Создание первого администратора<br>
│   │   └── seed_devices.py                  # Генерация тестовых данных<br>
│   ├── service/                             # Бизнес-логика<br>
│   │   ├── auth_service.py<br>
│   │   ├── device_service.py<br>
│   │   ├── jwt_service.py<br>
│   │   ├── monitoring_query_service.py<br>
│   │   ├── monitoring_scheduler.py<br>
│   │   ├── monitoring_service.py<br>
│   │   ├── ping_service.py<br>
│   │   ├── terminal_service.py<br>
│   │   └── user_service.py<br>
│   ├── tests/                               # Автоматические тесты (pytest)<br>
│   │   ├── conftest.py                      # Фикстуры (testcontainers, клиент, auth)<br>
│   │   ├── test_auth.py                     # Тесты авторизации<br>
│   │   ├── test_devices.py                  # Тесты устройств<br>
│   │   └── test_terminals.py                # Тесты терминалов<br>
│   └── main.py                              # Точка входа FastAPI<br>
├── migrations/                              # Миграции Alembic<br>
│   ├── versions/<br>
│   └── env.py<br>
├── docker-compose.yaml                      # Оркестрация контейнеров<br>
├── Dockerfile                               # Сборка образа приложения<br>
├── requirements.txt                         # Зависимости Python<br>
├── alembic.ini                              # Конфигурация Alembic<br>
├── application.yaml                         # Конфигурация приложения<br>
├── pytest.ini                               # Конфигурация pytest<br>
├── README.md                                # Документация проекта<br>
├── .env.example                             # Шаблон переменных окружения<br>
└── .gitignore                               # Исключения для Git<br>


## Архитектура

Приложение построено по трёхслойной архитектуре:

1. **Presentation Layer (роутеры)** — обработка HTTP-запросов, валидация входных данных через Pydantic, вызов сервисов.
2. **Business Logic Layer (сервисы)** — реализация бизнес-правил, координация между репозиториями.
3. **Data Access Layer (репозитории)** — работа с БД через SQLAlchemy ORM.

### Принципы

- **Разделение ответственности:** роутеры не содержат бизнес-логики, репозитории — бизнес-правил.
- **Асинхронность:** все операции ввода-вывода выполняются асинхронно.
- **Конфигурация через переменные окружения:** `.env` + `application.yaml`.
- **Обработка исключений:** централизованные exception handlers с корректными HTTP-кодами.
- **Логирование:** через стандартный `logging`.
- **OpenAPI/Swagger:** автоматически генерируется FastAPI.

## Механизм мониторинга

### Архитектура

Мониторинг реализован через `MonitoringScheduler` — фоновый процесс на базе `asyncio`, работающий независимо от HTTP-запросов.

### Принцип работы

1. **Загрузка устройств:** каждые 1 секунду планировщик загружает из БД устройства с `is_monitoring=True` батчами по 100 записей.
2. **Планирование задач:** для каждого устройства отслеживается время следующей проверки (`next_checks`). Если время наступило — создаётся `asyncio.Task`.
3. **Ограничение параллельности:** используется `asyncio.Semaphore` для ограничения количества одновременных проверок (настраивается через конфиг).
4. **Выполнение проверки:** `PingService` выполняет ICMP-ping, `MonitoringService` сохраняет результат и обновляет статус устройства.
5. **Отмена задач:** при установке `is_monitoring=False` или удалении устройства соответствующая задача отменяется через `task.cancel()`.
6. **Восстановление после перезапуска:** при старте приложения `MonitoringScheduler.run()` автоматически загружает все устройства с `is_monitoring=True` и начинает их мониторинг.

### Обработка гонок данных (race conditions)

- Внутри задачи выполняется повторная проверка `is_monitoring` устройства на случай, если оно было отключено между загрузкой списка и выполнением задачи.
- Отмена задач обрабатывается через `except asyncio.CancelledError`.

### Масштабируемость

- Архитектура не создаёт отдельный поток на устройство — используется пул задач в рамках одного event loop.
- Batch-загрузка устройств снижает нагрузку на БД.
- Semaphore ограничивает количество одновременных сетевых запросов.
__________________________
## Инструкция по запуску

### Вариант 1: Docker Compose (рекомендуемый)

1. Клонировать репозиторий
git clone <repo-url>
cd network-monitoring

2. Создать .env на основе примера
```bash
  cp .env.example .env
```
Инициализировать переменные в .env
3. Запустить контейнеры
```bash
  docker-compose up --build -d
```
4. Применить миграции
```bash
  docker-compose exec app alembic upgrade head
```
5. Создать первого администратора (выполняется один раз)
```bash
  docker-compose exec app python -m app.script.create_admin
```
6. Создать тестовые данные (опционально)
```bash
  docker-compose exec app python -m app.script.seed_devices
```
7. Проверить работу API и Swagger
curl http://localhost:8000/docs

8. Запустить автоматические тесты
```bash
  docker-compose exec app pytest -v
```

### Вариант 2: Локальный запуск
1. Создать виртуальное окружение
```bash
  python -m venv .venv
  source .venv/bin/activate
```

2. Установить зависимости
```bash
  pip install -r requirements.txt
```
3. Запустить PostgreSQL (через Docker)
```bash
  docker-compose up -d db
```
4. Создать .env
```bash
  cp .env.example .env
```
Инициализировать переменные в .env

5. Применить миграции
```bash
  alembic revision --autogenerate -m "create tables"
  alembic upgrade head
```
6. Создать первого администратора (выполняется один раз)
```bash
  python -m app.script.create_admin
```
7. Создать тестовые данные для проверки мониторинга
```bash
  python -m app.script.seed_devices
```
Скрипт создаст 5 устройств (3 доступных, 2 недоступных) и 5 терминалов.<br>
Через 30-60 секунд планировщик начнёт собирать статистику.

8. Запустить приложение
```bash
  uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
9. Проверить работу API и Swagger curl http://localhost:8000/docs

10. Запуск тестов
```bash
  pytest -v
```

### Особенности запуска

Для корректной работы ICMP-мониторинга (ping) контейнеру приложения передаётся возможность `NET_RAW` 
через параметр `cap_add` в `docker-compose.yaml`.<br><br>
Это позволяет выполнять сетевые проверки без запуска процесса от имени пользователя root.<br>

**Поведение без прав NET_RAW:**
Если по каким-то причинам контейнер/приложение запущены без прав `NET_RAW` 
(например, при ручном запуске приложения без `docker-compose`),<br>
библиотека `icmplib` не сможет создавать ICMP-сокеты.<br>
В этом случае `PingService` автоматически переключится в режим симуляции:
- Все проверки будут возвращать статус `UP`
- Время ответа будет генерироваться случайно в диапазоне 1-15 мс
- В логах будет выводиться предупреждение: <br>
`SocketPermissionError: ICMP ping requires NET_RAW capability. Using simulated response for *ip оборудования*`