
"""add prediction check constraints

Revision ID: 55f6f0592f45
Revises: 74d3677815a1
Create Date: 2026-12-24 17:51:02.297834
"""

from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = '55f6f0592f45'
down_revision: Union[str, Sequence[str], None] = '74d3677815a1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint(
        "check_prediction_bucket",
        "predictions",
        "bucket IN ('0-5', '6-10', '11-15', "
        "'16-20', '21-25', '26+')",
    )

    op.create_check_constraint(
        "check_prediction_points",
        "predictions",
        "points IN (0, 3, 10)",
    )

    op.create_check_constraint(
        "check_prediction_status",
        "predictions",
        "status IN ('pending', 'scored')",
    )


def downgrade() -> None:
    op.drop_constraint(
        "check_prediction_status",
        "predictions",
        type_="check",
    )

    op.drop_constraint(
        "check_prediction_points",
        "predictions",
        type_="check",
    )

    op.drop_constraint(
        "check_prediction_bucket",
        "predictions",
        type_="check",
    )
