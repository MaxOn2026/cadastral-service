"""
Репозиторий для работы с пользователями.

Предоставляет CRUD-операции для таблицы users.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User


class UserRepository:
    """Репозиторий для операций с пользователями."""

    def __init__(self, session: AsyncSession):
        """
        Инициализация репозитория.
        
        Args:
            session: Асинхронная сессия SQLAlchemy.
        """
        self.session = session

    async def get_by_username(self, username: str) -> User | None:
        """
        Находит пользователя по имени.
        
        Args:
            username: Имя пользователя.
        
        Returns:
            Объект User или None.
        """
        stmt = select(User).where(User.username == username)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        """
        Находит пользователя по email.
        
        Args:
            email: Email пользователя.
        
        Returns:
            Объект User или None.
        """
        stmt = select(User).where(User.email == email)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, user_data: dict) -> User:
        """
        Создаёт нового пользователя.
        
        Args:
            user_data: Словарь с данными пользователя.
        
        Returns:
            Созданный объект User.
        """
        user = User(**user_data)
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user