
from sqlalchemy import (
    Integer, String, ForeignKey, UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Prediction(Base):

    __tablename__ = "predictions"

    __table_args__ = (
        UniqueConstraint(
            "user_id", "match_id", "game_no",
            "innings", "over_index",
            name="uq_user_prediction_over"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False
    )

    match_id: Mapped[str] = mapped_column(
        ForeignKey("matches.id"), nullable=False
    )

    game_no: Mapped[int] = mapped_column(Integer, nullable=False)
    innings: Mapped[int] = mapped_column(Integer, nullable=False)
    over_index: Mapped[int] = mapped_column(Integer, nullable=False)

    bucket: Mapped[str] = mapped_column(
        String(10), nullable=False
    )

    points: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )
