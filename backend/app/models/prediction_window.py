
from sqlalchemy import (
    Integer,
    String,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class PredictionWindow(Base):
    __tablename__ = "prediction_windows"

    __table_args__ = (
        UniqueConstraint(
            "match_id",
            "game_no",
            "innings",
            "over_index",
            name="uq_prediction_window_over",
        ),
        CheckConstraint(
            "status IN ('open', 'locked', 'scored')",
            name="check_prediction_window_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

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

    status: Mapped[str] = mapped_column(
        String(20),
        default="open",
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
