"""
Конфигурация Alembic для выполнения миграций.

Загружает engine из app.database и metadata из моделей.
Поддерживает как offline, так и online режимы миграций.
"""
import asyncio
from logging.config import fileConfig

from alembic import context

from app.database import engine
from app.models.query import Base, QueryRecord
from app.models.user import User

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata
target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """
    Запуск миграций в offline режиме.
    
    Конфигурирует контекст только с URL без Engine.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection) -> None:
    """Вспомогательная синхронная функция для выполнения миграций."""
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    """Запуск миграций в online режиме с поддержкой asyncpg."""
    # Используем ваш асинхронный engine.connect()
    async with engine.connect() as connection:
        # Метод run_sync адаптирует синхронный код под асинхронное соединение
        await connection.run_sync(do_run_migrations)


if context.is_offline_mode():
    run_migrations_offline()
else:
    # Запускаем асинхронную функцию через событийно-ориентированный цикл asyncio
    asyncio.run(run_migrations_online())
