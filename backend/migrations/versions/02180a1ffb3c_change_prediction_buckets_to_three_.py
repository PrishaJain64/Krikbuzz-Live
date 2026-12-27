
"""change prediction buckets to three ranges

Revision ID: 02180a1ffb3c
Revises: 55f6f0592f45
"""

from alembic import op


revision = "02180a1ffb3c"
down_revision = "55f6f0592f45"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Remove the old restriction before changing existing values.
    op.drop_constraint(
        "check_prediction_bucket",
        "predictions",
        type_="check",
    )

    # Convert predicted buckets.
    op.execute("""
        UPDATE predictions
        SET bucket = '11+'
        WHERE bucket IN ('11-15', '16-20', '21-25', '26+')
    """)

    # Recalculate actual buckets from the actual runs.
    op.execute("""
        UPDATE predictions
        SET actual_bucket = CASE
            WHEN actual_runs IS NULL THEN NULL
            WHEN actual_runs <= 5 THEN '0-5'
            WHEN actual_runs <= 10 THEN '6-10'
            ELSE '11+'
        END
    """)

    # Convert prediction-window actual buckets.
    op.execute("""
        UPDATE prediction_windows
        SET actual_bucket = CASE
            WHEN actual_runs IS NULL THEN NULL
            WHEN actual_runs <= 5 THEN '0-5'
            WHEN actual_runs <= 10 THEN '6-10'
            ELSE '11+'
        END
    """)

    # Add the new restriction.
    op.create_check_constraint(
        "check_prediction_bucket",
        "predictions",
        "bucket IN ('0-5', '6-10', '11+')",
    )


def downgrade() -> None:
    raise NotImplementedError(
        "Downgrade is not supported because the original bucket "
        "distinctions cannot be recovered."
    )
