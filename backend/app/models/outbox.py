
from sqlalchemy import (
    String, Integer, Text, ForeignKey
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class OutboxEvent(Base):

    __tablename__ = "outbox_events"

    id: Mapped[int] = mapped_column(primary_key=True)

    event_id: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )

    match_id: Mapped[str] = mapped_column(
        ForeignKey("matches.id"), nullable=False
    )

    seq: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    event_type: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    payload: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30), default="pending", nullable=False
    )

    attempts: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )
