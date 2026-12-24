
from sqlalchemy import String, Integer, Date
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Match(Base):
    __tablename__ = "matches"

    id: Mapped[str] = mapped_column(String(100), primary_key=True)

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[str] = mapped_column(
        String(30), default="COMPLETED", nullable=False
    )

    current_game_no: Mapped[int] = mapped_column(
        Integer, default=1, nullable=False
    )

    match_date: Mapped[Date] = mapped_column(Date, nullable=True)
    competition: Mapped[str | None] = mapped_column(String(200))
    venue: Mapped[str | None] = mapped_column(String(250))

    toss_winner: Mapped[str | None] = mapped_column(String(100))
    toss_decision: Mapped[str | None] = mapped_column(String(30))

    winner: Mapped[str | None] = mapped_column(String(100))
    result_margin_runs: Mapped[int | None] = mapped_column(Integer)
