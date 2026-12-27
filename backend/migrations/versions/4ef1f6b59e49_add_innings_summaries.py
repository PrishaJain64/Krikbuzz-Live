"""add innings summaries"""
from alembic import op
import sqlalchemy as sa

revision = "b7c1d2e3f4a5"
down_revision = "901406d238d0"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "innings_summaries",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("match_id", sa.String(), sa.ForeignKey("matches.id"), nullable=False),
        sa.Column("innings", sa.Integer(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("highlights", sa.JSON(), nullable=False),
        sa.UniqueConstraint("match_id", "innings", name="uq_summary_match_innings"),
    )


def downgrade():
    op.drop_table("innings_summaries")
