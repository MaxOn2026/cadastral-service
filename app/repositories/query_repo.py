"""
Репозиторий для работы с записями кадастровых запросов.

Предоставляет CRUD-операции для таблицы query_record.
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.models.query import QueryRecord


class QueryRepository:
    """Репозиторий для операций с записями запросов."""

    def __init__(self, session: AsyncSession) -> None:
        """
        Инициализация репозитория.
        
        Args:
            session: Асинхронная сессия SQLAlchemy.
        """
        self.session = session

    async def save(self, cadastral_number: str, lat: float, lon: float) -> int:
        """
        Создаёт новую запись запроса и сохраняет в БД.
        
        Args:
            cadastral_number: Кадастровый номер.
            lat: Широта.
            lon: Долгота.
        
        Returns:
            ID созданной записи.
        """
        record = QueryRecord(
            cadastral_number=cadastral_number,
            longitude=lon,
            latitude=lat,
        )
        self.session.add(record)

        await self.session.commit()
        await self.session.refresh(record)

        return record.id

    async def update_result(self, query_id: int, result: bool) -> int | None:
        """
        Обновляет результат для записи запроса.
        
        Args:
            query_id: ID записи запроса.
            result: Результат (True/False).
        
        Returns:
            ID обновлённой записи или None.
        """
        stmt = (update(QueryRecord).where(QueryRecord.id == query_id)
                .values(result=result).returning(QueryRecord.id))

        res = await self.session.execute(stmt)
        await self.session.commit()
        return res.scalar_one_or_none()

    async def find_by_cadastral(self, cadastral_number: str, limit: int = None):
        """
        Находит все записи по кадастровому номеру.
        
        Args:
            cadastral_number: Кадастровый номер для поиска.
        
        Returns:
            Список записей, отсортированный по убыванию created_at.
        """
        stmt = ((select(QueryRecord).
                where(QueryRecord.cadastral_number == cadastral_number).
                    order_by(QueryRecord.created_at.desc())).
                    limit(limit))

        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_all(self):
        """
        Получает все записи запросов.
        
        Returns:
            Список всех записей, отсортированный по убыванию created_at.
        """
        stmt = select(QueryRecord).order_by(QueryRecord.created_at.desc())

        result = await self.session.execute(stmt)
        return result.scalars().all()