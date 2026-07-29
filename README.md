# Cadastral Service

FastAPI-сервис для обработки запросов по кадастровым номерам. Сервис эмулирует взаимодействие с внешним сервером, который может обрабатывать запрос до 60 секунд, возвращая результат `true` или `false`. Все данные запросов и результаты сохраняются в PostgreSQL.

## 📋 Содержание

- [Стек технологий](#-стек-технологий)
- [Архитектура](#-архитектура)
- [API-документация](#-api-документация)
- [Модели данных](#-модели-данных)
- [Запуск проекта](#-запуск-проекта)
- [Тестирование](#-тестирование)
- [Конфигурация](#-конфигурация)
- [Зависимости](#-зависимости)
- [Недочёты и баги](#-недочёты-и-баги)

## 🛠 Стек технологий

| Компонент | Технология |
|-----------|----------|
| Web-фреймворк | FastAPI 0.139+ |
| ORM | SQLAlchemy 2.0+ (async) |
| База данных | PostgreSQL 15 |
| Асинхронный драйвер БД | asyncpg 0.31+ |
| Миграции | Alembic 1.18+ |
| Контейнеризация | Docker + Docker Compose |
| Валидация | Pydantic v2 |
| Авторизация | JWT (python-jose) + Argon2 |
| Сервер | Uvicorn |

## 🏗 Архитектура

```
cadastr_service/
├── app/
│   ├── __init__.py
│   ├── main.py                  # Точка входа, создание FastAPI-приложения
│   ├── config.py                # Конфигурация (pydantic-settings) + валидация SECRET_KEY
│   ├── database.py              # Подключение к БД, engine, session
│   ├── dependencies.py          # Зависимости FastAPI (DI + JWT-аутентификация)
│   ├── security.py              # JWT-токены, хеширование паролей (Argon2)
│   ├── models/                  # SQLAlchemy модели
│   │   ├── __init__.py
│   │   ├── query.py             # QueryRecord — таблица запросов
│   │   └── user.py              # User — таблица пользователей
│   ├── schemas/                 # Pydantic-схемы (DTO)
│   │   ├── __init__.py
│   │   ├── query.py             # QueryRequest, QueryResponse, HistoryItem, HistoryResponse
│   │   ├── responses.py         # ErrorResponse, PingResponse
│   │   └── security.py          # Token, TokenData, UserCreate, UserResponse, UserInDB
│   ├── routers/                 # API-роутеры
│   │   ├── __init__.py
│   │   ├── auth.py              # POST /auth/register, POST /auth/token, GET /auth/me
│   │   ├── ping.py              # GET /ping — health-check
│   │   ├── query.py             # POST /query — обработка запроса
│   │   ├── result.py            # GET /result — эмуляция внешнего сервера
│   │   └── history.py           # GET /history — история запросов
│   ├── services/                # Бизнес-логика
│   │   ├── __init__.py
│   │   ├── query_service.py     # QueryService — обработка запросов
│   │   └── auth_service.py      # AuthService — регистрация/авторизация
│   ├── repositories/            # Data Access Layer
│   │   ├── __init__.py
│   │   ├── query_repo.py        # QueryRepository — CRUD для запросов
│   │   └── user_repo.py         # UserRepository — CRUD для пользователей
│   └── utils/
│       ├── __init__.py
│       └── validators.py        # Валидаторы кадастровых номеров и координат
├── migrations/                  # Alembic-миграции
│   ├── env.py
│   ├── script.py.mako
│   ├── README
│   └── versions/
│       ├── 0a87a9be4ded_create_queries_table.py
│       └── 2a212269971f_add_users_table.py
├── docker/
│   ├── Dockerfile               # Образ приложения (python:3.14)
│   └── docker-compose.yml       # Оркестрация (app + db + healthcheck)
├── tests/                       # Pytest-тесты
│   ├── __init__.py
│   ├── conftest.py              # Фикстуры (mock-репозитории, сервисы)
│   ├── test_config.py           # Валидация конфигурации
│   ├── test_validators.py       # Валидаторы кадастровых номеров/координат
│   ├── test_schemas.py          # Pydantic-схемы
│   ├── test_security.py         # JWT-токены и хеширование паролей
│   ├── test_auth_service.py     # AuthService
│   └── test_query_service.py    # QueryService
├── alembic.ini                  # Конфигурация Alembic
├── pyproject.toml               # Зависимости (pyproject) + настройки pytest
├── requirements.txt             # Зависимости (pip), полный список
├── test_main.http               # HTTP-запросы для тестирования в IDE
├── .env                         # Переменные окружения (локальные)
├── .gitignore
└── README.md                    # Документация
```

### Слои приложения

```
┌─────────────────────────────────────────────────────┐
│                API Layer (Routers)                    │
│   auth.py | query.py | result.py | history.py |       │
│   ping.py                                              │
└────────────────────────┬─────────────────────────────┘
                         │ Depends()
┌────────────────────────▼─────────────────────────────┐
│                Service Layer                           │
│   QueryService  |  AuthService                         │
│   Бизнес-логика, бизнес-правила                        │
└────────────────────────┬─────────────────────────────┘
                         │
┌────────────────────────▼─────────────────────────────┐
│              Repository Layer                          │
│   QueryRepository  |  UserRepository                   │
│   Data Access Layer, CRUD-операции                     │
└────────────────────────┬─────────────────────────────┘
                         │
┌────────────────────────▼─────────────────────────────┐
│                Database Layer                          │
│   PostgreSQL + asyncpg + SQLAlchemy ORM (async)        │
└───────────────────────────────────────────────────────┘
```

## 📡 API-документация

### 1. `GET /ping` — Health-check

Проверка работоспособности сервера.

**Ответ 200 OK:**
```json
{
  "error": false,
  "message": "pong",
  "status_code": 200,
  "detail": null
}
```

### 2. `POST /query` — Обработка запроса

Принимает кадастровый номер и координаты, сохраняет запрос в БД, эмулирует обращение к внешнему серверу (задержка 1–60 сек), возвращает результат.

**Требует авторизацию** (Bearer JWT-токен).

| Поле | Тип | Обязательный | Описание |
|------|-----|:---:|----------|
| `cadastral_number` | string | ✅ | Кадастровый номер (формат: `XX:XX:NNNNNNN:NNN`) |
| `longitude` | float | ✅ | Долгота (−180 … 180) |
| `latitude` | float | ✅ | Широта (−90 … 90) |

**Пример запроса:**
```bash
curl -X POST http://localhost:8000/query \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "cadastral_number": "77:01:0001001:1234",
    "longitude": 37.6173,
    "latitude": 55.7558
  }'
```

**Ответ 200 OK:**
```json
{
  "result": true,
  "message": "Query Processed"
}
```

### 3. `GET /result` — Эмуляция внешнего сервера

Эндпоинт эмулирует внешний сервер: задержка 1–60 секунд, случайный результат `true`/`false`.

**Требует авторизацию** (Bearer JWT-токен).

**Ответ 200 OK:**
```json
{
  "result": true
}
```

### 4. `GET /history` — История всех запросов

Возвращает список всех запросов с пагинацией по `limit`.

**Требует авторизацию** (Bearer JWT-токен).

> ⚠️ **Внимание:** в текущей реализации получение всей истории (без `cadastral_number`) не работает корректно — см. [Недочёты и баги, п. 3](#3-не-реализовано-получение-всей-истории-без-cadastral_number).

| Параметр | Тип | По умолчанию | Описание |
|----------|-----|:---:|----------|
| `limit` | int | 100 | Кол-во записей (1 … 1000) |

**Пример запроса:**
```bash
curl http://localhost:8000/history?limit=50 \
  -H "Authorization: Bearer <TOKEN>"
```

**Ответ 200 OK:**
```json
{
  "total": 50,
  "items": [
    {
      "id": 42,
      "cadastral_number": "77:01:0001001:1234",
      "longitude": 37.6173,
      "latitude": 55.7558,
      "created_at": "2026-07-26T12:00:00",
      "result": true
    }
  ]
}
```

### 5. `GET /history?cadastral_number=...` — История по кадастровому номеру

Возвращает все запросы, отфильтрованные по кадастровому номеру.

**Требует авторизацию** (Bearer JWT-токен).

| Параметр | Тип | Обязательный | Описание |
|----------|-----|:---:|----------|
| `cadastral_number` | string | ❌ | Кадастровый номер для фильтрации |
| `limit` | int | 100 | Кол-во записей (1 … 1000) |

**Пример запроса:**
```bash
curl "http://localhost:8000/history?cadastral_number=77:01:0001001:1234&limit=20" \
  -H "Authorization: Bearer <TOKEN>"
```

**Ответ 200 OK:**
```json
{
  "total": 5,
  "items": [
    {
      "id": 10,
      "cadastral_number": "77:01:0001001:1234",
      "longitude": 37.6173,
      "latitude": 55.7558,
      "created_at": "2026-07-26T14:00:00",
      "result": false
    }
  ]
}
```

### 6. Авторизация

Сервис использует JWT-аутентификацию (OAuth2 Password Flow).

**Регистрация:**
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "full_name": "Test User",
    "password": "password123"
  }'
```

**Ответ 201 Created:**
```json
{
  "username": "testuser",
  "email": "test@example.com",
  "full_name": "Test User",
  "disabled": false
}
```

**Получение токена:**
```bash
curl -X POST http://localhost:8000/auth/token \
  -d "username=testuser&password=password123"
```

**Ответ 200 OK:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

**Получение информации о текущем пользователе:**
```bash
curl http://localhost:8000/auth/me \
  -H "Authorization: Bearer <JWT_TOKEN>"
```

**Ответ 200 OK:**
```json
{
  "username": "testuser",
  "email": "test@example.com",
  "full_name": "Test User",
  "disabled": false
}
```

**Использование токена:**
```
Authorization: Bearer <JWT_TOKEN>
```

## 🗄 Модели данных

### `QueryRecord` — Таблица запросов

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | Integer (PK) | Первичный ключ |
| `cadastral_number` | String | Кадастровый номер |
| `longitude` | Float | Долгота |
| `latitude` | Float | Широта |
| `result` | Boolean | Результат запроса |
| `created_at` | DateTime | Время создания запроса |

### `User` — Таблица пользователей

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | Integer (PK) | Первичный ключ |
| `username` | String(50) (UNIQUE) | Имя пользователя |
| `email` | String(100) (UNIQUE) | Email |
| `full_name` | String(100) (nullable) | Полное имя |
| `hashed_password` | String(255) | Хеш пароля (Argon2) |
| `disabled` | Boolean | Блокировка аккаунта |

### Pydantic-схемы

| Схема | Файл | Описание |
|------|------|----------|
| `QueryRequest` | `schemas/query.py` | Входные данные: кадастровый номер, координаты (regex + ge/le) |
| `QueryResponse` | `schemas/query.py` | Ответ: `result: bool`, `message: str` |
| `HistoryItem` | `schemas/query.py` | Одна запись истории (from_attributes) |
| `HistoryResponse` | `schemas/query.py` | Ответ истории: `total: int`, `items: list[HistoryItem]` |
| `ErrorResponse` | `schemas/responses.py` | Стандартная ошибка: `error`, `message`, `status_code`, `detail` |
| `PingResponse` | `schemas/responses.py` | Health-check ответ (наследуется от ErrorResponse, `error=False`) |
| `Token` | `schemas/security.py` | JWT-токен: `access_token`, `token_type` |
| `TokenData` | `schemas/security.py` | Декодированный токен: `username` |
| `UserBase` | `schemas/security.py` | Базовая схема: `username`, `email`, `full_name` |
| `UserCreate` | `schemas/security.py` | Регистрация: `UserBase` + `password` |
| `UserResponse` | `schemas/security.py` | Ответ с данными пользователя (from_attributes) |
| `UserInDB` | `schemas/security.py` | Пользователь в БД: `UserResponse` + `hashed_password` |

## 🚀 Запуск проекта

### Локальный запуск (без Docker)

**Требования:**
- Python 3.14+
- PostgreSQL 15+

**Шаги:**

1. **Создать и активировать виртуальное окружение:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Установить зависимости:**
   ```bash
   pip install -r requirements.txt
   # или
   pip install -e .
   ```

3. **Настроить переменные окружения:**
   ```bash
   export DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/cadastral
   export LOCAL_DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/cadastral
   export SECRET_KEY=your-secret-key-here-change-in-production
   export ALGORITHM=HS256
   ```

4. **Запустить PostgreSQL:**
   ```bash
   docker run --name postgres-cadastral \
     -e POSTGRES_USER=user \
     -e POSTGRES_PASSWORD=password \
     -e POSTGRES_DB=cadastral \
     -p 5432:5432 \
     -d postgres:15-alpine
   ```

5. **Применить миграции (если нужно):**
   ```bash
   alembic upgrade head
   ```

6. **Запустить сервер:**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

7. **Открыть документацию API:**
   - Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`

### Запуск с Docker Compose

**Требования:** Docker и Docker Compose

**Шаги:**

1. **Собрать и запустить сервисы:**
   ```bash
   docker compose -f docker/docker-compose.yml up --build
   ```

2. **Запустить в фоновом режиме:**
   ```bash
   docker compose -f docker/docker-compose.yml up --build -d
   ```

3. **Остановить сервисы:**
   ```bash
   docker compose -f docker/docker-compose.yml down
   ```

4. **Остановить и удалить volumes:**
   ```bash
   docker compose -f docker/docker-compose.yml down -v
   ```

**Доступ:**
- Приложение: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- PostgreSQL: `localhost:5432`

## 🧪 Тестирование

Проект содержит юнит-тесты на базе `pytest` + `pytest-asyncio` + `pytest-mock`.

**Структура тестов:**

| Файл | Что тестирует |
|------|---------------|
| `tests/conftest.py` | Общие фикстуры: mock-репозитории, сервисы, тестовые данные |
| `tests/test_config.py` | Валидация `Settings` (пустой/короткий/слабый `SECRET_KEY`) |
| `tests/test_validators.py` | `is_valid_cadastral_number`, `is_valid_coordinates` |
| `tests/test_schemas.py` | Pydantic-схемы: `QueryRequest`, `QueryResponse`, `UserCreate`, `Token`, `HistoryResponse` |
| `tests/test_security.py` | `get_password_hash`/`verify_password`, `create_access_token`/`decode_access_token` |
| `tests/test_auth_service.py` | `AuthService.register`, `AuthService.authenticate` |
| `tests/test_query_service.py` | `QueryService.process_query`, `QueryService.get_history_item` |

**Запуск тестов:**
```bash
# Убедитесь, что установлен dev-зависимости
pip install -e ".[dev]"  # или pip install pytest pytest-asyncio pytest-mock

# Запуск всех тестов
pytest

# Запуск с подробным выводом
pytest -v

# Запуск конкретного файла
pytest tests/test_security.py
```

**Настройки pytest** (в `pyproject.toml`):
```toml
[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
```

> **Примечание:** Тесты `test_schemas.py` документируют известный баг — `pattern`-валидатор применён к `float`-полям (`latitude`, `longitude`) в схеме `QueryRequest`, что вызывает `TypeError` в Pydantic v2.

## ⚙️ Конфигурация

Конфигурация загружается из переменных окружения через `pydantic-settings` (файл `app/config.py`).

Приложение читает `.env` файл в корне проекта (`model_config = {'env_file': '.env'}`).

### Переменные окружения

| Переменная | По умолчанию | Описание |
|------------|:---:|----------|
| `DATABASE_URL` | — | URL подключения к PostgreSQL (production, asyncpg) |
| `LOCAL_DATABASE_URL` | — | URL подключения к БД (локально, может быть SQLite) |
| `SECRET_KEY` | — | Секретный ключ для подписи JWT-токенов (мин. 32 символа) |
| `ALGORITHM` | — | Алгоритм подписи JWT |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Время жизни access-токена в минутах |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | Время жизни refresh-токена в днях |

### Валидация `SECRET_KEY`

При запуске `Settings` проверяет `SECRET_KEY`:
- **Не пустой** — иначе `ValueError`
- **Минимум 32 символа** — иначе `ValueError`
- **Не из списка известных слабых ключей** (`KNOWN_WEAK_KEYS`) — иначе `ValueError`

Сгенерировать надёжный ключ:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Пример `.env`

```env
DATABASE_URL='postgresql+asyncpg://user:password@localhost:5432/cadastral'
LOCAL_DATABASE_URL='sqlite+aiosqlite:///./cadastr.db'
SECRET_KEY="<сгенерированный ключ минимум 32 символа>"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

## 📦 Зависимости

Зависимости описаны в двух файлах:

| Файл | Назначение |
|------|------------|
| `pyproject.toml` | Основное описание проекта и зависимостей (PEP 621) |
| `requirements.txt` | Полный зафиксированный список пакетов (для Docker/CI) |

### Основные зависимости

| Пакет | Версия | Назначение |
|-------|--------|------------|
| `fastapi` | >=0.139.2 | Web-фреймворк |
| `uvicorn` | >=0.51.0 | ASGI-сервер |
| `sqlalchemy` | >=2.0.51 | ORM (async) |
| `asyncpg` | >=0.31.0 | Асинхронный драйвер PostgreSQL |
| `aiosqlite` | >=0.22.1 | Асинхронный драйвер SQLite (для локальной разработки/тестов) |
| `alembic` | >=1.18.5 | Миграции |
| `pydantic` | >=2.13.4 | Валидация (с плагином `email`) |
| `pydantic-settings` | >=2.14.2 | Конфигурация из `.env` |
| `python-jose` | >=3.5.0 | JWT |
| `passlib` | >=1.7.4 | Хеширование паролей (Argon2) |
| `python-multipart` | >=0.0.32 | Парсинг форм (OAuth2) |

### Dev-зависимости

| Пакет | Версия | Назначение |
|-------|--------|------------|
| `pytest` | >=9.1.1 | Тестовый фреймворк |
| `pytest-asyncio` | >=1.4.0 | Поддержка async-тестов |
| `pytest-mock` | >=3.15.1 | Удобный mocker fixture |

## 📝 Чек-лист соответствия ТЗ

| Требование | Статус | Примечание |
|------------|:---:|----------|
| Принимает кадастровый номер, широту, долготу | ✅ | `QueryRequest` с Pydantic-валидацией |
| Эмуляция внешнего сервера (до 60 сек) | ✅ | `random.randint(1, 60)` |
| Возврат true/false | ✅ | `random.choice([True, False])` |
| Сохранение данных в БД | ✅ | `QueryRepository` |
| API истории всех запросов | ✅ | `GET /history` |
| API истории по кадастровому номеру | ✅ | `GET /history?cadastral_number=...` |
| Эндпоинт `/query` | ✅ | POST, с авторизацией |
| Эндпоинт `/result` | ✅ | GET, с авторизацией |
| Эндпоинт `/history` | ✅ | GET, с авторизацией |
| Эндпоинт `/ping` | ✅ | GET, без авторизации |
| Эндпоинт `/auth/register` | ✅ | POST |
| Эндпоинт `/auth/token` | ✅ | POST (OAuth2 Password Flow) |
| Эндпоинт `/auth/me` | ✅ | GET, с авторизацией |
| Авторизация (JWT) | ✅ | Bearer-токен, Argon2 |
| CORS | ✅ | CORSMiddleware настроен |
| Обработка ошибок БД | ✅ | Exception handlers для PostgresError и SQLAlchemyError |
| Валидация SECRET_KEY | ✅ | Проверка длины и списка слабых ключей |
| Dockerfile | ✅ | `docker/Dockerfile` (python:3.14) |
| Docker Compose | ✅ | `docker/docker-compose.yml` с healthcheck |
| Python 3.14 | ✅ | Единая версия в pyproject.toml и Dockerfile |
| FastAPI (async роуты) | ✅ | Асинхронные роуты, lifespan |
| PostgreSQL | ✅ | asyncpg драйвер |
| asyncpg в requirements | ✅ | Полный список зависимостей |
| Alembic | ⚠️ | Миграции пустые (таблицы создаются через `create_all`) |
| Pytest-тесты | ✅ | 6 тестовых файлов (валидаторы, схемы, security, сервисы, конфиг) |
| `.env`-файл | ✅ | Поддерживается pydantic-settings |


## 📊 Диаграмма потока запроса

```
Клиент
  │
  ├─ POST /query (с JWT)
  │   │
  │   ├─ 1. Валидация Pydantic (схема QueryRequest)
  │   ├─ 2. Проверка JWT-токена (get_current_active_user)
  │   ├─ 3. QueryRepository.save() → INSERT в БД
  │   ├─ 4. asyncio.sleep(1-60 сек) ← эмуляция внешнего сервера
  │   ├─ 5. QueryRepository.update_result() → UPDATE в БД
  │   └─ 6. Возврат результата {result: bool}
  │
  ├─ GET /history?limit=50 (с JWT)
  │   │
  │   ├─ 1. Проверка JWT-токена
  │   ├─ 2. QueryRepository.get_all() → SELECT * FROM queries
  │   └─ 3. Возврат {total, items: [...]}
  │
  ├─ GET /history?cadastral_number=77:01:... (с JWT)
  │   │
  │   ├─ 1. Проверка JWT-токена
  │   ├─ 2. Валидация кадастрового номера
  │   ├─ 3. QueryRepository.find_by_cadastral() → SELECT WHERE
  │   └─ 4. Возврат {total, items: [...]}
  │
  ├─ GET /result (с JWT)
  │   │
  │   ├─ 1. Проверка JWT-токена (get_current_active_user)
  │   ├─ 2. asyncio.sleep(1-60 сек)
  │   └─ 3. Возврат {result: bool}
  │
  └─ GET /ping
      │
      └─ Возврат {message: "pong", status_code: 200}
```

## 🐛 Недочёты и баги

В ходе анализа кода выявлены следующие недочёты. Часть из них документирована в тестах.

### 1. `pattern`-валидатор на `float`-полях в `QueryRequest`

**Файл:** `app/schemas/query.py`

Поля `latitude` и `longitude` имеют тип `float`, но к ним применён строковый валидатор `pattern` (regex). В Pydantic v2 это вызывает `TypeError` при любой попытке инстанцировать модель с числовыми значениями. В результате эндпоинт `POST /query` фактически неработоспособен — любой валидный запрос приводит к ошибке 500.

**Решение:** убрать `pattern` с `float`-полей, оставив только `ge`/`le`-ограничения.

### 2. Сломанная логика ответа в `GET /history`

**Файл:** `app/routers/history.py`

Логика обработки результата в `get_by_number` инвертирована:
```python
if not result:          # пустой список → 404 (корректно)
    ...
if result:              # непустой список → 400 "Cadastral number is not valid" (БАГ)
    ...
```
После блока `if not result` (который возвращает ответ) второй блок `if result` выполняется всегда для непустого результата и возвращает ошибку 400. Таким образом, при найденных записях клиент получает 400 вместо 200 с данными.

**Решение:** переписать логику — возвращать `HistoryResponse` при непустом результате, `ErrorResponse` (404) при пустом.

### 3. Не реализовано получение всей истории (без `cadastral_number`)

**Файлы:** `app/routers/history.py`, `app/services/query_service.py`

Метод `QueryService.get_history_item()` всегда вызывает `repo.find_by_cadastral(cadastral_number, limit)`. Если `cadastral_number` не передан (`None`), запрос ищет записи с `cadastral_number IS NULL`, а не возвращает все записи. Метод `QueryRepository.get_all()` существует, но нигде не вызывается.

**Решение:** в сервисе проверять `cadastral_number` — если `None`, вызывать `get_all(limit)`; иначе `find_by_cadastral(...)`.

### 4. Дублирование поля `SECRET_KEY` в `Settings`

**Файл:** `app/config.py`

Поле `SECRET_KEY` объявлено дважды (строки 22 и 25). Хотя pydantic-settings использует последнее определение, это усложняет чтение и может привести к путанице.

**Решение:** убрать дубликат.

### 5. Тестовые зависимости в основных `dependencies`

**Файл:** `pyproject.toml`

`pytest`, `pytest-asyncio`, `pytest-mock` добавлены и в `[project.dependencies]`, и в `[dependency-groups.dev]`. Инструменты тестирования не должны попадать в production-зависимости.

**Решение:** убрать тестовые пакеты из `[project.dependencies]`, оставить только в `[dependency-groups.dev]`.

### 6. Несоответствие healthcheck в `docker-compose.yml`

**Файл:** `docker/docker-compose.yml`

Healthcheck использует `pg_isready -U user -d cadastral`, но сервис `db` создаёт пользователя `postgres` (а не `user`). Healthcheck может падать из-за неверного имени пользователя. Переменная `DATABASE_URL` в сервисе `app` также ссылается на `user:password`, что не совпадает с учётными данными БД (`postgres:postgres`).

**Решение:** выровнять учётные данные между `DATABASE_URL`, healthcheck и `POSTGRES_USER/PASSWORD`.