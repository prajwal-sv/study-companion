"""add embedding to chunks

Revision ID: 8e0c47a9fb4d
Revises: d0f83ab470b4
Create Date: 2026-12-01 14:50:54.886383

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8e0c47a9fb4d'
down_revision: Union[str, Sequence[str], None] = 'd0f83ab470b4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# Turn on pgvector and add the embedding column
def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.execute("ALTER TABLE chunks ADD COLUMN embedding vector(3072)")


# Undo: remove the column
def downgrade() -> None:
    op.execute("ALTER TABLE chunks DROP COLUMN embedding")
