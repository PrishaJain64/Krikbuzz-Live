"""add source sequence to balls

Revision ID: 901406d238d0
Revises: 02180a1ffb3c
Create Date: 2026-12-25 17:36:30.769128

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '901406d238d0'
down_revision: Union[str, Sequence[str], None] = '02180a1ffb3c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.create_table(
        'commentaries',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('match_id', sa.String(length=100), nullable=False),
        sa.Column('source_seq', sa.Integer(), nullable=False),
        sa.Column('text', sa.Text(), nullable=False),
        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            server_default=sa.text('now()'),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(['match_id'], ['matches.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint(
            'match_id',
            'source_seq',
            name='uq_commentary_match_source_seq',
        ),
    )

    op.add_column(
        'balls',
        sa.Column('source_seq', sa.Integer(), nullable=True),
    )

    # Backfill stable identities for original deliveries.
    op.execute("""
        UPDATE balls
        SET source_seq = seq
        WHERE game_no = 1
    """)


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_column('balls', 'source_seq')
    op.drop_table('commentaries')


