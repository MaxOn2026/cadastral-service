from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.models.query import QueryRecord


class QueryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def save(self, cadastral_number: str, lat: float, lon: float)-> int:
        record = QueryRecord(
            cadastral_number=cadastral_number,
            longitude=lon,
            latitude=lat,
        )
        self.session.add(record)

        await self.session.commit()
        await self.session.refresh(record)

        return record.id

    async def update_result(self, query_id, result):
        stmt = (update(QueryRecord).where(QueryRecord.id == query_id)
                .values(result=result).returning(QueryRecord.id))

        res = await self.session.execute(stmt)
        await self.session.commit()
        return res.scalar_one_or_none()

    async def find_by_cadastral(self, cadastral_number: str):
        stmt = select(QueryRecord).where(QueryRecord.cadastral_number == cadastral_number).order_by(QueryRecord.created_at.desc())

        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_all(self):
        stmt = select(QueryRecord).order_by(QueryRecord.created_at.desc())

        result = await self.session.execute(stmt)
        return result.scalars().all()