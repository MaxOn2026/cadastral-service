"""
Создание таблицы users для хранения учётных записей пользователей.

Revision ID: 2a212269971f
Revises: 0a87a9be4ded
Create Date: 2026-07-26 21:15:09.239516

Таблица создаётся через SQLAlchemy Base.metadata.create_all() в main.py при старте.
Для production необходимо сгенерировать миграции через alembic autogenerate
или написать явные SQL-операторы.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2a212269971f'
down_revision: Union[str, None] = '0a87a9be4ded'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Создаёт таблицу users.
    
    """
    pass


def downgrade() -> None:
    """
    Удаляет таблицу users.
    
    """
    pass
