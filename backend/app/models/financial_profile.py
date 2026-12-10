
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class FinancialProfile(Base):
    __tablename__ = "financial_profiles"

    __table_args__ = (
        CheckConstraint(
            "monthly_income >= 0",
            name="non_negative_monthly_income",
        ),
        CheckConstraint(
            "monthly_expenses >= 0",
            name="non_negative_monthly_expenses",
        ),
        CheckConstraint(
            "total_savings >= 0",
            name="non_negative_total_savings",
        ),
        CheckConstraint(
            "risk_tolerance IN ('low', 'medium', 'high')",
            name="valid_risk_tolerance",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )

    monthly_income: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        default=Decimal("0.00"),
        nullable=False,
    )

    monthly_expenses: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        default=Decimal("0.00"),
        nullable=False,
    )

    total_savings: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        default=Decimal("0.00"),
        nullable=False,
    )

    risk_tolerance: Mapped[str] = mapped_column(
        String(20),
        default="medium",
        nullable=False,
    )

    financial_goals: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    employment_status: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    currency: Mapped[str] = mapped_column(
        String(3),
        default="ETB",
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
        back_populates="financial_profile",
    )

    @property
    def monthly_balance(self) -> Decimal:
        return self.monthly_income - self.monthly_expenses

    @property
    def savings_rate(self) -> float:
        if self.monthly_income <= 0:
            return 0.0

        rate = (
            self.monthly_balance / self.monthly_income
        ) * Decimal("100")

        return float(rate)

    def __repr__(self):
        return (
            f"<FinancialProfile("
            f"id={self.id}, "
            f"user_id={self.user_id}, "
            f"income={self.monthly_income}"
            f")>"
        )
