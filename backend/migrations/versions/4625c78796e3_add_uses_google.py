"""flag accounts that sign in with Google

Revision ID: f2a9c6d4b1e8
Revises: e5b8d1c3a7f9
"""
from alembic import op
import sqlalchemy as sa

revision = "f2a9c6d4b1e8"
down_revision = "e5b8d1c3a7f9"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("uses_google", sa.Boolean(), server_default=sa.false(), nullable=False))


def downgrade() -> None:
    op.drop_column("users", "uses_google")
