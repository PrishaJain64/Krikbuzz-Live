"""add user profile fields

Revision ID: d2d33c2a6980
Revises: b7c1d2e3f4a5
Create Date: 2026-12-26 06:46:52.706535

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd2d33c2a6980'
down_revision: Union[str, Sequence[str], None] = 'b7c1d2e3f4a5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:
    op.add_column(
        'users',
        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            server_default=sa.text('now()'),
            nullable=False
        )
    )

    op.add_column(
        'users',
        sa.Column(
            'avatar_type',
            sa.String(length=20),
            server_default='preset',
            nullable=False
        )
    )

    op.add_column(
        'users',
        sa.Column('avatar_id', sa.String(length=50), nullable=True)
    )

    op.add_column(
        'users',
        sa.Column('avatar_url', sa.String(length=500), nullable=True)
    )

    op.add_column(
        'users',
        sa.Column('avatar_public_id', sa.String(length=255), nullable=True)
    )

    op.add_column(
        'users',
        sa.Column('backdrop_url', sa.String(length=500), nullable=True)
    )

    op.add_column(
        'users',
        sa.Column('backdrop_public_id', sa.String(length=255), nullable=True)
    )

    op.create_check_constraint(
        'check_avatar_type',
        'users',
        "avatar_type IN ('preset', 'custom')"
    )

    op.alter_column(
        'users',
        'avatar_type',
        server_default=None
    )


def downgrade() -> None:
    op.drop_constraint(
        'check_avatar_type',
        'users',
        type_='check'
    )

    op.drop_column('users', 'backdrop_public_id')
    op.drop_column('users', 'backdrop_url')
    op.drop_column('users', 'avatar_public_id')
    op.drop_column('users', 'avatar_url')
    op.drop_column('users', 'avatar_id')
    op.drop_column('users', 'avatar_type')
    op.drop_column('users', 'created_at')

