"""remove profile backdrop

Revision ID: c9a1f4e7b2d8
Revises: 4ab304430cf7
"""
from alembic import op
import sqlalchemy as sa

revision = "c9a1f4e7b2d8"
down_revision = "4ab304430cf7"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_column("users", "backdrop_url")
    op.drop_column("users", "backdrop_public_id")


def downgrade() -> None:
    op.add_column("users", sa.Column("backdrop_url", sa.String(length=500), nullable=True))
    op.add_column("users", sa.Column("backdrop_public_id", sa.String(length=255), nullable=True))
