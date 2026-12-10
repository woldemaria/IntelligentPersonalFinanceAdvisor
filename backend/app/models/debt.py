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


class Debt(Base):
    __tablename__ = "debts"

    __table_args__ = (
        CheckConstraint(
            "principal_amount > 0",
            name="positive_debt_principal",
        ),
        CheckConstraint(
            "outstanding_balance >= 0",
            name="non_negative_outstanding_balance",
        ),
        CheckConstraint(
            "interest_rate >= 0 AND interest_rate <= 100",
            name="valid_debt_interest_rate",
        ),
        CheckConstraint(
            "status IN ('active', 'paid', 'cancelled')",
            name="valid_debt_status",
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

    lender_name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    principal_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    outstanding_balance: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    interest_rate: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=Decimal("0.00"),
        nullable=False,
    )

    minimum_payment: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2),
        nullable=True,
    )

    currency: Mapped[str] = mapped_column(
        String(3),
        default="ETB",
        nullable=False,
    )

    start_date: Mapped[date] = mapped_column(
        Date,
        default=date.today,
        nullable=False,
    )

    due_date: Mapped[date | None] = mapped_column(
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
        back_populates="debts",
    )

    @property
    def amount_repaid(self) -> Decimal:
        return max(
            Decimal("0.00"),
            self.principal_amount - self.outstanding_balance,
        )

    @property
    def repayment_percentage(self) -> float:
        if self.principal_amount <= 0:
            return 0.0

        percentage = (
            self.amount_repaid / self.principal_amount
        ) * Decimal("100")

        return float(min(percentage, Decimal("100")))

    @property
    def is_paid(self) -> bool:
        return self.outstanding_balance == Decimal("0.00")

    def __repr__(self):
        return (
            f"<Debt("
            f"id={self.id}, "
            f"name='{self.name}', "
            f"balance={self.outstanding_balance}"
            f")>"
        )
