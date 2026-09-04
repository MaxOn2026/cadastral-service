"""
Точка входа в приложение Cadastral Service.

Создаёт FastAPI-приложение с lifespan-хуком для инициализации и очистки базы данных.
Регистрирует все роутеры: аутентификация, ping, query, result, history.
"""

import os
from contextlib import asynccontextmanager

from asyncpg import PostgresError
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.database import engine
from app.routers.auth import router as auth_router
from app.routers.history import router as history_router
from app.routers.ping import router as ping_router
from app.routers.query import router as query_router
from app.routers.result import router as result_router

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan-хук для управления ресурсами.

    При старте: ничего не создаёт — схема управляется через Alembic.
    При остановке: освобождает подключение к БД.
    """
    yield
    await engine.dispose()


app = FastAPI(lifespan=lifespan)

origins = os.getenv("ALLOWED_ORIGINS")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # Разрешенные домены (можно ["*"] для всех)
    allow_credentials=True,  # Разрешить куки и авторизацию
    allow_methods=["*"],  # Разрешить все методы (GET, POST и т.д.)
    allow_headers=["*"],  # Разрешить все заголовки
)


@app.exception_handler(PostgresError)
async def postgres_error_handler(request, exc):
    return JSONResponse(
        status_code=500, content={"detail": "Ошибка базы данных. Попробуйте позже."}
    )


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_error_handler(request, exc):
    return JSONResponse(
        status_code=500, content={"detail": "Ошибка запроса к базе данных."}
    )


app.include_router(auth_router)
app.include_router(ping_router)
app.include_router(query_router)
app.include_router(result_router)
app.include_router(history_router)
