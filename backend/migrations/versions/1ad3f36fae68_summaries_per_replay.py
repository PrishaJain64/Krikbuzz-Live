"""keep innings summaries per replay

Revision ID: e5b8d1c3a7f9
Revises: c9a1f4e7b2d8
"""
from alembic import op
import sqlalchemy as sa

revision = "e5b8d1c3a7f9"
down_revision = "c9a1f4e7b2d8"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("innings_summaries", sa.Column("game_no", sa.Integer(), server_default="1", nullable=False))
    op.drop_constraint("uq_summary_match_innings", "innings_summaries", type_="unique")
    op.create_unique_constraint("uq_summary_match_game_innings", "innings_summaries",
                                ["match_id", "game_no", "innings"])


def downgrade() -> None:
    op.execute("DELETE FROM innings_summaries")  # they are regenerated on demand
    op.drop_constraint("uq_summary_match_game_innings", "innings_summaries", type_="unique")
    op.drop_column("innings_summaries", "game_no")
    op.create_unique_constraint("uq_summary_match_innings", "innings_summaries", ["match_id", "innings"])
