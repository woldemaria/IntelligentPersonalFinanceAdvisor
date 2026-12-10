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


class Budget(Base):
    __tablename__ = "budgets"

    __table_args__ = (
        CheckConstraint(
            "amount > 0",
            name="positive_budget_amount",
        ),
        CheckConstraint(
            "spent_amount >= 0",
            name="non_negative_spent_amount",
        ),
        CheckConstraint(
            "period IN ('daily', 'weekly', 'monthly', 'yearly', 'custom')",
            name="valid_budget_period",
        ),
        CheckConstraint(
            "end_date >= start_date",
            name="valid_budget_date_range",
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

    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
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

    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    spent_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        default=Decimal("0.00"),
        nullable=False,
    )

    currency: Mapped[str] = mapped_column(
        String(3),
        default="ETB",
        nullable=False,
    )

    period: Mapped[str] = mapped_column(
        String(20),
        default="monthly",
        nullable=False,
    )

    start_date: Mapped[date] = mapped_column(
        Date,
        default=date.today,
        nullable=False,
    )

    end_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        default=True,
        nullable=False,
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
        back_populates="budgets",
    )

    category = relationship("Category")

    @property
    def remaining_amount(self) -> Decimal:
        return self.amount - self.spent_amount

    @property
    def percentage_used(self) -> float:
        if self.amount <= 0:
            return 0.0

        return float(
            (self.spent_amount / self.amount) * Decimal("100")
        )

    @property
    def is_exceeded(self) -> bool:
        return self.spent_amount > self.amount

    def __repr__(self):
        return (
            f"<Budget("
            f"id={self.id}, "
            f"name='{self.name}', "
            f"amount={self.amount}, "
            f"spent={self.spent_amount}"
            f")>"
        )
