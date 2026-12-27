
from sqlalchemy import (
    String,
    Integer,
    CheckConstraint,
    DateTime,
    Boolean,
    false,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class User(Base):

    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            "role IN ('fan', 'admin')",
            name="check_user_role"
        ),
        CheckConstraint(
            "avatar_type IN ('preset', 'custom')",
            name="check_avatar_type"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    # Google accounts cannot reset a password here
    uses_google: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=false(),
        nullable=False
    )

    role: Mapped[str] = mapped_column(
        String(20),
        default="fan",
        nullable=False
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    avatar_type: Mapped[str] = mapped_column(
        String(20),
        default="preset",
        nullable=False
    )

    avatar_id: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    avatar_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    avatar_public_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
