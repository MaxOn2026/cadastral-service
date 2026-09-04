"""
Подключение к базе данных.

Создаёт асинхронный engine SQLAlchemy и factory для создания сессий.
Использует asyncpg драйвер для PostgreSQL.
"""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    # echo=True,
    # connect_args={"check_same_thread": False}
)

AsyncSessionLocal = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)


async def get_db():
    """
    Dependency-инъекция для получения сессии БД.

    Создаёт сессию при запросе и автоматически закрывает её после.
    Используется через Depends(get_db) в роутерах.
    """
    async with AsyncSessionLocal() as session:
        yield session
