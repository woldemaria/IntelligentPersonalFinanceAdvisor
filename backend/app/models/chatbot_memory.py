
from datetime import datetime, timezone

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class ChatbotMemory(Base):
    """Stores one long-term chatbot summary per user."""

    __tablename__ = "chatbot_memories"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            name="uq_chatbot_memories_user_id",
        ),
        Index(
            "ix_chatbot_memories_updated_at",
            "updated_at",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    summary: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="",
    )

    last_summarized_message_id: Mapped[int | None] = mapped_column(
        ForeignKey("chat_history.id", ondelete="SET NULL"),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
        onupdate=utc_now,
    )

    def __repr__(self) -> str:
        return (
            f"ChatbotMemory(id={self.id!r}, "
            f"user_id={self.user_id!r})"
        )
