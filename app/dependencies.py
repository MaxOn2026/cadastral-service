from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.repositories.query_repo import QueryRepository
from app.services.query_service import QueryService


def get_repository(session: AsyncSession = Depends(get_db)):
    return QueryRepository(session)

def get_query_service(session: AsyncSession = Depends(get_db)):
    return QueryService(session)