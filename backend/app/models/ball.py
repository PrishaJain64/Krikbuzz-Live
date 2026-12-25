
from sqlalchemy import (
    Integer, String, Boolean, ForeignKey, UniqueConstraint,
    Float, JSON
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Ball(Base):
    __tablename__ = "balls"

    __table_args__ = (
        UniqueConstraint(
            "match_id", "seq",
            name="uq_ball_match_seq"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    match_id: Mapped[str] = mapped_column(
        ForeignKey("matches.id"), nullable=False
    )

    game_no: Mapped[int] = mapped_column(Integer, nullable=False)
    seq: Mapped[int] = mapped_column(Integer, nullable=False)
    source_seq: Mapped[int | None] = mapped_column(Integer, nullable=True)

    innings: Mapped[int] = mapped_column(Integer, nullable=False)

    # Original Cricsheet delivery information
    over_index: Mapped[int] = mapped_column(Integer, nullable=False)
    actual_delivery: Mapped[str | None] = mapped_column(String(20))
    ball_in_over: Mapped[int] = mapped_column(Integer, nullable=False)

    # Players involved
    batter: Mapped[str] = mapped_column(String(100), nullable=False)
    non_striker: Mapped[str] = mapped_column(String(100), nullable=False)
    bowler: Mapped[str] = mapped_column(String(100), nullable=False)

    # Runs
    total_runs: Mapped[int] = mapped_column(Integer, default=0)
    batter_runs: Mapped[int] = mapped_column(Integer, default=0)
    extras: Mapped[int] = mapped_column(Integer, default=0)

    extra_type: Mapped[str | None] = mapped_column(String(50))
    extras_detail: Mapped[dict | None] = mapped_column(JSON)

    # Wickets
    is_legal: Mapped[bool] = mapped_column(Boolean, default=True)
    is_wicket: Mapped[bool] = mapped_column(Boolean, default=False)
    wickets_detail: Mapped[list | None] = mapped_column(JSON)

    player_out: Mapped[str | None] = mapped_column(String(100))
    dismissal_type: Mapped[str | None] = mapped_column(String(50))
    fielders: Mapped[list | None] = mapped_column(JSON)

    # Scoreboard snapshot AFTER this delivery
    cumulative_runs: Mapped[int] = mapped_column(Integer, default=0)
    cumulative_wickets: Mapped[int] = mapped_column(Integer, default=0)
    cumulative_legal_balls: Mapped[int] = mapped_column(Integer, default=0)

    # Run rates after this delivery
    crr: Mapped[float] = mapped_column(Float, default=0.0)
    rrr: Mapped[float | None] = mapped_column(Float)
