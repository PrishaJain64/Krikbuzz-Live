
from sqlalchemy import (
    Integer,
    String,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    DateTime,
)
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class Prediction(Base):
    __tablename__ = "predictions"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "match_id",
            "game_no",
            "innings",
            "over_index",
            name="uq_user_prediction_over",
        ),
        CheckConstraint(
            "bucket IN ('0-5', '6-10', '11-15', "
            "'16-20', '21-25', '26+')",
            name="check_prediction_bucket",
        ),
        CheckConstraint(
            "points IN (0, 3, 10)",
            name="check_prediction_points",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
    )

    match_id: Mapped[str] = mapped_column(
        ForeignKey("matches.id"),
        nullable=False,
    )

    game_no: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    innings: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    over_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    bucket: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
    )

    # pending until the over has finished
    # scored after the actual over total is known
    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        nullable=False,
    )

    actual_runs: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    actual_bucket: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True,
    )

    points: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    scored_at: Mapped[DateTime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
