"""
Инициализация пакета моделей.

Единственный Base для всех моделей проекта.
"""

from sqlalchemy.orm import declarative_base

Base = declarative_base()

from app.models.query import QueryRecord  # noqa: E402, F401
from app.models.user import User  # noqa: E402, F401
