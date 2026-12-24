
from sqlalchemy import Integer, String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Innings(Base):
    __tablename__ = "innings"

    __table_args__ = (
        UniqueConstraint(
            "match_id",
            "game_no",
            "innings_number",
            name="uq_innings_identity"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    match_id: Mapped[str] = mapped_column(
        ForeignKey("matches.id"), nullable=False
    )

    game_no: Mapped[int] = mapped_column(Integer, nullable=False)
    innings_number: Mapped[int] = mapped_column(Integer, nullable=False)

    batting_team: Mapped[str] = mapped_column(String(100), nullable=False)
    bowling_team: Mapped[str] = mapped_column(String(100), nullable=False)

    target: Mapped[int | None] = mapped_column(Integer)

    runs: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    wickets: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    legal_balls: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
