"""
SQLAlchemy модель для записей кадастровых запросов.

Описывает таблицу query_record для хранения истории запросов.
"""

from datetime import datetime, UTC

from sqlalchemy import func, String
from sqlalchemy.orm import declarative_base, Mapped, mapped_column

Base = declarative_base()


class QueryRecord(Base):
    """
    Модель записи кадастрового запроса.
    
    Таблица: query_record
    Хранит информацию о каждом запросе: кадастровый номер,
    координаты, время создания и результат обработки.
    """
    __tablename__ = 'query_record'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    cadastral_number: Mapped[str] = mapped_column(String(15), nullable=False)
    longitude: Mapped[float] = mapped_column()
    latitude: Mapped[float] = mapped_column()
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    result: Mapped[bool] = mapped_column(default=False)