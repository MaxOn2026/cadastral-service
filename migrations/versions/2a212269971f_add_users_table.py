"""add users table

Revision ID: 2a212269971f
Revises: 0a87a9be4ded
Create Date: 2026-07-26 21:15:09.239516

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
    pass


def downgrade() -> None:
    pass
