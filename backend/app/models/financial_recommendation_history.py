
from datetime import datetime, timezone

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


def utc_now() -> datetime:
    """Return the current UTC date and time."""
    return datetime.now(timezone.utc)


class FinancialRecommendationHistory(Base):
    """
    Stores a historical snapshot of a user's financial recommendations.

    Each record preserves the financial snapshot, risk assessment,
    recommendations, and suggested actions generated at that time.
    """

    __tablename__ = "financial_recommendation_history"

    __table_args__ = (
        CheckConstraint(
            "recommendation_count >= 0",
            name="recommendation_count_non_negative",
        ),
        Index(
            "ix_financial_recommendation_history_user_created",
            "user_id",
            "created_at",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    reporting_period: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="all_recorded_transactions",
    )

    risk_level: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="low",
    )

    recommendation_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    snapshot_data: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
        server_default=func.current_timestamp(),
    )

    user: Mapped["User"] = relationship(
        back_populates="financial_recommendation_histories",
    )

    def __repr__(self) -> str:
        return (
            "FinancialRecommendationHistory("
            f"id={self.id!r}, "
            f"user_id={self.user_id!r}, "
            f"risk_level={self.risk_level!r})"
        )

