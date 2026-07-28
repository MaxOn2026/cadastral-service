"""
SQLAlchemy модель для пользователей.

Описывает таблицу users для хранения учётных записей.
"""

from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import declarative_base, Mapped, mapped_column

Base = declarative_base()


class User(Base):
    """
    Модель пользователя системы.
    
    Таблица: users
    Хранит учётные данные пользователей для аутентификации.
    """
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(max_length=50, unique=True, nullable=False, index=True)
    email: Mapped[str] = mapped_column(max_length=100, unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(max_length=100, nullable=True)
    hashed_password: Mapped[str] = mapped_column(max_length=255, nullable=False)
    disabled: Mapped[bool] = mapped_column(default=False)