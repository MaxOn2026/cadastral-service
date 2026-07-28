"""
Сервис для обработки кадастровых запросов.

Содержит бизнес-логику: сохранение запроса, эмуляция внешнего сервера,
получение истории.
"""

import asyncio
import random
from app.repositories.query_repo import QueryRepository


class QueryService:
    """Сервис для обработки кадастровых запросов."""

    def __init__(self, repo: QueryRepository):
        """
        Инициализация сервиса.
        
        Args:
            repo: Репозиторий для работы с БД.
        """
        self.repo = repo

    async def process_query(self, cadastral_number: str, lat: float, lon: float) -> bool:
        """
        Обрабатывает кадастровый запрос.
        
        Сохраняет запрос в БД, эмулирует обращение к внешнему серверу
        (задержка 1-60 секунд), сохраняет и возвращает результат.
        
        Args:
            cadastral_number: Кадастровый номер.
            lat: Широта.
            lon: Долгота.
        
        Returns:
            Результат запроса (True/False).
        """
        query_id = await self.repo.save(cadastral_number, lat, lon)

        delay = random.randint(1, 60)
        await asyncio.sleep(delay)

        result = random.choice([True, False])

        await self.repo.update_result(query_id, result)
        return result


    async def get_history_item(self, cadastral_number: str, limit: int = None):
        """
        Получает записи по кадастровому номеру.
        
        Args:
            cadastral_number: Кадастровый номер.
        
        Returns:
            Список записей по кадастровому номеру.
        """
        return await self.repo.find_by_cadastral(cadastral_number, limit)