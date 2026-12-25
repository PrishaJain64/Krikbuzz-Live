from datetime import datetime

from sqlalchemy import (
    ForeignKey,
    Integer,
    Text,
    DateTime,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Commentary(Base):
    __tablename__ = "commentaries"

    __table_args__ = (
        UniqueConstraint(
            "match_id",
            "source_seq",
            name="uq_commentary_match_source_seq",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    match_id: Mapped[str] = mapped_column(
        ForeignKey("matches.id"),
        nullable=False,
    )

    source_seq: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )