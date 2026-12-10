from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class SavingsGoal(Base):
    __tablename__ = "savings_goals"

    __table_args__ = (
        CheckConstraint(
            "target_amount > 0",
            name="positive_savings_target",
        ),
        CheckConstraint(
            "saved_amount >= 0",
            name="non_negative_saved_amount",
        ),
        CheckConstraint(
            "status IN ('active', 'completed', 'cancelled')",
            name="valid_savings_goal_status",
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
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    target_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    saved_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        default=Decimal("0.00"),
        nullable=False,
    )

    currency: Mapped[str] = mapped_column(
        String(3),
        default="ETB",
        nullable=False,
    )

    target_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="active",
        nullable=False,
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    user = relationship(
        "User",
        back_populates="savings_goals",
    )

    @property
    def remaining_amount(self) -> Decimal:
        return max(
            Decimal("0.00"),
            self.target_amount - self.saved_amount,
        )

    @property
    def progress_percentage(self) -> float:
        if self.target_amount <= 0:
            return 0.0

        percentage = (
            self.saved_amount / self.target_amount
        ) * Decimal("100")

        return float(min(percentage, Decimal("100")))

    @property
    def is_completed(self) -> bool:
        return self.saved_amount >= self.target_amount

    def __repr__(self):
        return (
            f"<SavingsGoal("
            f"id={self.id}, "
            f"name='{self.name}', "
            f"target={self.target_amount}, "
            f"saved={self.saved_amount}"
            f")>"
        )
