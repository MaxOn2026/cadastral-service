import asyncio
import random
from app.repositories.query_repo import QueryRepository

class QueryService:
    def __init__(self, repo: QueryRepository):
        self.repo = repo

    async def process_query(self, cadastral_number, lat, lon):
        query_id = await self.repo.save(cadastral_number, lat, lon)
        delay = random.randint(1, 60)
        await asyncio.sleep(delay)
        result = random.choice([True, False])
        await self.repo.update_result(query_id, result)
        return result

    async def get_history(self):
        return await self.repo.get_all()

    async def get_history_item(self, cadastral_number):
        return await self.repo.find_by_cadastral(cadastral_number)