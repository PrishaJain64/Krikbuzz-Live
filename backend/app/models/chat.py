
from sqlalchemy import String, Integer, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ChatMessage(Base):

    __tablename__ = "chat_messages"

    id: Mapped[int] = mapped_column(primary_key=True)

    match_id: Mapped[str] = mapped_column(
        ForeignKey("matches.id"), nullable=False
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False
    )

    text: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    moderation_status: Mapped[str] = mapped_column(
        String(30), default="pending", nullable=False
    )
