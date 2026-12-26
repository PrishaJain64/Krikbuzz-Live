
from sqlalchemy import Boolean, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class NotificationPreference(Base):
    __tablename__ = "notification_preferences"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True
    )

    push_notifications: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    live_ticker_alerts: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    wicket_notifications: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )
