
from sqlalchemy import (
    Integer, String, Boolean, ForeignKey,
    UniqueConstraint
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

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    match_id: Mapped[str] = mapped_column(
        ForeignKey("matches.id"),
        nullable=False
    )

    game_no: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    seq: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    innings: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    over_index: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    total_runs: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )

    batter_runs: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )

    extras: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )

    extra_type: Mapped[str | None] = mapped_column(
        String(30), nullable=True
    )

    is_legal: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )

    is_wicket: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
