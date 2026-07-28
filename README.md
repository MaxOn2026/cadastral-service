# Cadastral Service

FastAPI-сервис для обработки запросов по кадастровым номерам. Сервис эмулирует взаимодействие с внешним сервером, который может обрабатывать запрос до 60 секунд, возвращая результат `true` или `false`. Все данные запросов и результаты сохраняются в PostgreSQL.

## 📋 Содержание

- [Стек технологий](#-стек-технологий)
- [Архитектура](#-архитектура)
- [API-документация](#-api-документация)
- [Модели данных](#-модели-данных)
- [Запуск проекта](#-запуск-проекта)
- [Конфигурация](#-конфигурация)
- [TODO — Уязвимости и недочёты](#-todo--уязвимости-и-недочёты)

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
cadastral_service/
├── app/
│   ├── main.py                  # Точка входа, создание FastAPI-приложения
│   ├── config.py                # Конфигурация (pydantic-settings)
│   ├── database.py              # Подключение к БД, engine, session
│   ├── dependencies.py          # Зависимости FastAPI (DI)
│   ├── security.py              # JWT-токены, хеширование паролей
│   ├── models/                  # SQLAlchemy модели
│   │   ├── query.py             # QueryRecord — таблица запросов
│   │   └── user.py              # User — таблица пользователей
│   ├── schemas/                 # Pydantic-схемы (DTO)
│   │   ├── query.py             # QueryRequest, QueryResponse, HistoryItem
│   │   ├── responses.py         # ErrorResponse
│   │   └── security.py          # UserCreate, TokenData, UserInDB
│   ├── routers/                 # API-роутеры
│   │   ├── query.py             # POST /query — обработка запроса
│   │   ├── result.py            # GET /result — эмуляция внешнего сервера
│   │   ├── history.py           # GET /history — история запросов
│   │   ├── ping.py              # GET /ping — health-check
│   │   └── auth.py              # POST /auth/register, /auth/token
│   ├── services/                # Бизнес-логика
│   │   ├── query_service.py     # QueryService — обработка запросов
│   │   └── auth_service.py      # AuthService — регистрация/авторизация
│   ├── repositories/            # Data Access Layer
│   │   ├── query_repo.py        # QueryRepository — CRUD для запросов
│   │   └── user_repo.py         # UserRepository — CRUD для пользователей
│   └── utils/
│       └── validators.py        # Валидаторы кадастровых номеров и координат
├── migrations/                  # Alembic-миграции
│   ├── env.py
│   └── versions/
│       ├── 0a87a9be4ded_create_queries_table.py
│       └── 2a212269971f_add_users_table.py
├── docker/
│   ├── Dockerfile               # Образ приложения
│   └── docker-compose.yml       # Оркестрация (app + db)
├── alembic.ini                  # Конфигурация Alembic
├── pyproject.toml               # Зависимости (pyproject)
├── requirements.txt             # Зависимости (pip)
└── README.md                    # Документация
```

### Слои приложения

```
┌─────────────────────────────────────────┐
│           API Layer (Routers)            │
│   query.py | result.py | history.py     │
│                | ping.py                 │
└────────────────┬────────────────────────┘
                 │ Depends()
┌────────────────▼────────────────────────┐
│         Service Layer                    │
│   QueryService  |  AuthService           │
│   Бизнес-логика, бизнес-правила          │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│       Repository Layer                   │
│   QueryRepository  |  UserRepository     │
│   Data Access Layer, CRUD-операции       │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│         Database Layer                   │
│   PostgreSQL + asyncpg + SQLAlchemy ORM  │
└─────────────────────────────────────────┘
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

**Ответ 200 OK:**
```json
{
  "result": true
}
```

### 4. `GET /history` — История всех запросов

Возвращает список всех запросов с пагинацией по `limit`.

**Требует авторизацию** (Bearer JWT-токен).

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

**Получение токена:**
```bash
curl -X POST http://localhost:8000/auth/token \
  -d "username=testuser&password=password123"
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
| `username` | String (UNIQUE) | Имя пользователя |
| `email` | String (UNIQUE) | Email |
| `full_name` | String (nullable) | Полное имя |
| `hashed_password` | String | Хеш пароля (Argon2) |
| `disabled` | Boolean | Блокировка аккаунта |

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

## ⚙️ Конфигурация

Конфигурация загружается из переменных окружения через `pydantic-settings` (файл `app/config.py`):

| Переменная | По умолчанию | Описание |
|------------|:---:|----------|
| `DATABASE_URL` | — | URL подключения к PostgreSQL (production) |
| `LOCAL_DATABASE_URL` | — | URL подключения к PostgreSQL (локально) |
| `SECRET_KEY` | — | Секретный ключ для подписи JWT-токенов |
| `ALGORITHM` | `HS256` | Алгоритм подписи JWT |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Время жизни access-токена в минутах |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | Время жизни refresh-токена в днях |

## 📝 Чек-лист соответствия ТЗ

| Требование | Статус | Примечание |
|------------|:---:|----------|
| Принимает кадастровый номер, широту, долготу | ✅ | `QueryRequest` |
| Эмуляция внешнего сервера (до 60 сек) | ✅ | `random.randint(1, 60)` |
| Возврат true/false | ✅ | `random.choice([True, False])` |
| Сохранение данных в БД | ✅ | `QueryRepository` |
| API истории всех запросов | ✅ | `GET /history` |
| API истории по кадастровому номеру | ✅ | `GET /history?cadastral_number=...` |
| Эндпоинт `/query` | ✅ | POST |
| Эндпоинт `/ping` | ✅ | GET |
| Эндпоинт `/history` | ✅ | GET |
| Эндпоинт `/result` | ✅ | GET |
| Dockerfile | ✅ | `docker/Dockerfile` |
| Docker Compose | ✅ | `docker/docker-compose.yml` |
| README | ✅ | Заполнен |
| Python 3.9+ | ⚠️ | Указано 3.14+ в pyproject |
| FastAPI (async роуты) | ✅ | |
| PostgreSQL | ✅ | |
| asyncpg | ⚠️ | Указан в pyproject, но не в requirements.txt |
| Alembic / raw SQL migrations | ⚠️ | Миграции пустые |
| Docker | ✅ | |
| Docker Compose | ✅ | |
| Pytest | ❌ | Отсутствует |

## 🚨 TODO — Уязвимости и недочёты

Ниже перечислены发现的问题, которые были выявлены при анализе кода. Каждый пункт — это TODO-комментарий, добавленный в код.

### 🔴 Критические уязвимости

**TODO-001: Утечка контекста сессии в QueryRepository**
> **Файл:** `app/repositories/query_repo.py`, метод `save()`
> 
> Метод вызывает `self.session.commit()` и `self.session.refresh()` внутри репозитория. В контексте FastAPI сессия создаётся и закрывается через `get_db` dependency. Если между `commit()` и `refresh()` произойдёт ошибка, сессия может оказаться в нестабильном состоянии.
> 
> **Рекомендация:** Использовать `await session.flush()` + `await session.refresh()`, а `commit()` выносить на уровень сервиса или роутера.

**TODO-002: Блокировка event loop длительными операциями**
> **Файл:** `app/services/query_service.py`, метод `process_query()`
> **Файл:** `app/routers/result.py`, функция `get_result()`
> 
> `asyncio.sleep(delay)` с задержкой до 60 секунд блокирует event loop для одного запроса. При одновременных запросах от разных пользователей это приведёт к накоплению ожиданий и возможному исчерпанию ресурсов.
> 
> **Рекомендация:** Использовать асинхронную очередь задач (Celery, ARQ, или asyncio.Queue с пулом workers) для обработки длительных запросов. Возвращать клиенту `task_id` и эндпоинт для проверки статуса.

**TODO-004: Публичный эндпоинт /result без аутентификации**
> **Файл:** `app/routers/result.py`
> 
> Эндпоинт `/result` доступен без JWT-токена. Это противоречит архитектуре, где все запросы должны проходить через аутентификацию.
> 
> **Рекомендация:** Добавить `Depends(get_current_active_user)` или явно отметить эндпоинт как публичный с обоснованием.

**TODO-005: Секретный ключ в коде/конфигурации**
> **Файл:** `app/security.py`
> 
> В `docker-compose.yml` используются жёстко заданные учётные данные (`user:password`). В `pyproject.toml` нет упоминания `.env` файла. Секретный ключ для JWT не имеет safeguards.
> 
> **Рекомендация:** Использовать `.env` файл с `.env.example` шаблоном. Добавить проверку на слабый `SECRET_KEY` при запуске.

**TODO-006: Миграции Alembic пустые**
> **Файл:** `migrations/versions/0a87a9be4ded_create_queries_table.py`
> **Файл:** `migrations/versions/2a212269971f_add_users_table.py`
> 
> Методы `upgrade()` и `downgrade()` не содержат никаких SQL-операторов. Таблицы создаются неявно через SQLAlchemy `Base.metadata.create_all()`, который вызывается в `lifespan` в `main.py`.
> 
> **Рекомендация:** Сгенерировать миграции через `alembic autogenerate -m "..."` или написать явные SQL-операторы для `upgrade()`/`downgrade()`.

### 🟡 Средние проблемы

**TODO-007: Дублирование роутера в history.py**
> **Файл:** `app/routers/history.py`
> 
> Один и тот же путь `GET /` определён дважды с разными параметрами. FastAPI может некорректно маршрутизировать запросы с query-параметрами.
> 
> **Рекомендация:** Объединить оба эндпоинта в один, используя опциональный параметр `cadastral_number`.

**TODO-008: Непоследовательная валидация кадастрового номера**
> **Файл:** `app/routers/query.py`
> **Файл:** `app/routers/history.py`
> 
> В `QueryRequest` используется Pydantic-валидация через regex-паттерн. В `history.py` используется функция `is_valid_cadastral_number()`. В `query.py` дополнительно проверяется `if not request.cadastral_number` — что избыточно, т.к. Pydantic уже валидирует.
> 
> **Рекомендация:** Использовать единый механизм валидации. Убрать избыточную проверку в `query.py`.

**TODO-009: Неправильный тип возврата в /query**
> **Файл:** `app/routers/query.py`
> 
> При ошибке (пустой кадастровый номер) возвращается `ErrorResponse`, который не соответствует `response_model=QueryResponse`. FastAPI может не сериализовать это корректно.
> 
> **Рекомендация:** Использовать `HTTPException` вместо ручного возврата `ErrorResponse`.

**TODO-010: N+1 проблема и отсутствие pagination**
> **Файл:** `app/services/query_service.py`
> **Файл:** `app/repositories/query_repo.py`
> 
> Метод `get_all()` загружает ВСЕ записи из БД без лимита/пагинации. `get_history()` в роутере применяет `[:limit]` уже в Python-коде, что означает загрузку всех записей в память.
> 
> **Рекомендация:** Добавить `LIMIT`/`OFFSET` на уровне SQL-запроса в репозитории.

**TODO-011: Отсутствует обработка ошибок**
> **Файл:** `app/main.py`
> 
> Нет глобальных exception handlers для `asyncpg.Error`, `SQLAlchemyError` и других. Пользователь увидит сырые traceback-сообщения.
> 
> **Рекомендация:** Добавить `@app.exception_handler` для `RequestValidationError`, `HTTPException`, `Exception`.

**TODO-012: CORS не настроен**
> **Файл:** `app/main.py`
> 
> Нет middleware для CORS. Браузерные запросы с других доменов будут заблокированы.
> 
> **Рекомендация:** Добавить `CORSMiddleware` с явно указанными allowed origins.

### 🟢 Низкие проблемы / улучшения

**TODO-013: Версия Python в pyproject.toml vs Dockerfile**
> **Файл:** `pyproject.toml`
> 
> Указано `requires-python = ">=3.14"`, но Dockerfile использует `python:3.11-slim`. Фактическое окружение — Python 3.14 (видно из `.cpython-314.pyc`).
> 
> **Рекомендация:** Привести версии к единому значению.

**TODO-014: requirements.txt неполный**
> **Файл:** `requirements.txt`
> 
> Содержит только 5 пакетов, хотя `pyproject.toml` содержит значительно больше зависимостей (uvicorn, passlib, python-jose, asyncpg и др.).
> 
> **Рекомендация:** Синхронизировать `requirements.txt` с `pyproject.toml`.

**TODO-015: Дублирование логики задержки**
> **Файл:** `app/services/query_service.py`
> **Файл:** `app/routers/result.py`
> 
> Оба места содержат `random.randint(1, 60)` и `asyncio.sleep`. Логика дублируется.
> 
> **Рекомендация:** Вынести в константу или отдельную утилиту.

**TODO-017: Не используется `model_config` в `ErrorResponse`**
> **Файл:** `app/schemas/responses.py`
> 
> `ErrorResponse` содержит поле `error: bool = True`, но в реальном API FastAPI возвращает стандартный формат ошибок. Свой формат может запутать потребителей API.
> 
> **Рекомендация:** Либо использовать стандартный `HTTPException`, либо документировать кастомный формат.

**TODO-018: Отсутствует логирование**
> **Файл:** `app/main.py`
> 
> Нет настроенного логирования. Отладка в production будет невозможна.
> 
> **Рекомендация:** Добавить `logging` с форматированным выводом в JSON для production.

**TODO-019: В docker-compose.yml несоответствие имён БД**
> **Файл:** `docker/docker-compose.yml`
> 
> В `environment.POSTGRES_DB` указано `cadastral`, но в `DATABASE_URL` — `cadastrial-service` (опечатка). В `alembic.ini` — `cadastral`.
> 
> **Рекомендация:** Привести имена баз данных к единому виду.

**TODO-020: В ping-эндпоинте используется `ErrorResponse` как response_model**
> **Файл:** `app/routers/ping.py`
> 
> Health-check эндпоинт использует схему `ErrorResponse` с полем `error`, хотя возвращает статус 200 и сообщение `pong`. Это вводит в заблуждение.
> 
> **Рекомендация:** Создать отдельную схему `PingResponse` или использовать строку `"pong"`.

**TODO-021: Отсутствуют тесты**
> **Файл:** (отсутствует)
> 
> В требованиях указан `Pytest`, но тестовые файлы отсутствуют.
> 
> **Рекомендация:** Добавить тесты для роутеров, сервисов и репозиториев.

**TODO-022: Volume mount в docker-compose**
> **Файл:** `docker/docker-compose.yml`
> 
> Используется `volumes: - ../:/app`, что монтирует весь проект внутрь контейнера. В production это небезопасно — код должен быть собран в образ.
> 
> **Рекомендация:** Убрать volume mount для production-сборки.

**TODO-023: `--reload` в Dockerfile**
> **Файл:** `docker/Dockerfile`
> 
> Используется `--reload` флаг uvicorn, который предназначен только для development. В production это снижает производительность.
> 
> **Рекомендация:** Разделить Dockerfile на `Dockerfile.dev` и `Dockerfile.prod`.

---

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
  ├─ GET /result
  │   │
  │   ├─ 1. asyncio.sleep(1-60 сек)
  │   └─ 2. Возврат {result: bool}
  │
  └─ GET /ping
      │
      └─ Возврат {message: "pong", status_code: 200}
```