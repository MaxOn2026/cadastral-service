"""
SQLAlchemy модель для пользователей.

Описывает таблицу users для хранения учётных записей.
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.models import Base


class User(Base):
    """
    Модель пользователя системы.
    
    Таблица: users
    Хранит учётные данные пользователей для аутентификации.
    """
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(100), nullable=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    disabled: Mapped[bool] = mapped_column(default=False)