"""
Создание таблицы query_record для хранения кадастровых запросов.

Revision ID: 0a87a9be4ded
Revises: 
Create Date: 2026-07-22 23:27:19.032648

Таблица создаётся через SQLAlchemy Base.metadata.create_all() в main.py при старте.
Для production необходимо сгенерировать миграции через alembic autogenerate
или написать явные SQL-операторы.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0a87a9be4ded'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Создаёт таблицу query_record.
    
    """
    pass


def downgrade() -> None:
    """
    Удаляет таблицу query_record.
    
    """
    pass
