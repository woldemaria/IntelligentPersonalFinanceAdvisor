
from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class RecurringTransactionBase(BaseModel):
    title: str = Field(
        min_length=2,
        max_length=150,
    )

    description: str | None = Field(
        default=None,
        max_length=1000,
    )

    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2,
    )

    transaction_type: Literal[
        "income",
        "expense",
    ]

    category_id: int | None = Field(
        default=None,
        gt=0,
    )

    frequency: Literal[
        "daily",
        "weekly",
        "monthly",
        "yearly",
    ]

    currency: str = Field(
        default="ETB",
        min_length=3,
        max_length=3,
        pattern=r"^[A-Z]{3}$",
    )

    start_date: date

    next_due_date: date

    end_date: date | None = None

    @model_validator(mode="after")
    def validate_dates(self):
        if self.next_due_date < self.start_date:
            raise ValueError(
                "Next due date cannot be earlier than start date."
            )

        if self.end_date is not None:
            if self.end_date < self.start_date:
                raise ValueError(
                    "End date cannot be earlier than start date."
                )

            if self.next_due_date > self.end_date:
                raise ValueError(
                    "Next due date cannot be later than end date."
                )

        return self


class RecurringTransactionCreate(RecurringTransactionBase):
    pass


class RecurringTransactionUpdate(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )

    description: str | None = Field(
        default=None,
        max_length=1000,
    )

    amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=12,
        decimal_places=2,
    )

    transaction_type: Literal[
        "income",
        "expense",
    ] | None = None

    category_id: int | None = Field(
        default=None,
        gt=0,
    )

    frequency: Literal[
        "daily",
        "weekly",
        "monthly",
        "yearly",
    ] | None = None

    currency: str | None = Field(
        default=None,
        min_length=3,
        max_length=3,
        pattern=r"^[A-Z]{3}$",
    )

    start_date: date | None = None

    next_due_date: date | None = None

    end_date: date | None = None

    is_active: bool | None = None


class RecurringTransactionResponse(RecurringTransactionBase):
    id: int
    user_id: int
    is_active: bool
    last_processed_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RecurringTransactionSummary(BaseModel):
    total_recurring_transactions: int
    active_recurring_transactions: int
    inactive_recurring_transactions: int
    monthly_recurring_income: Decimal
    monthly_recurring_expenses: Decimal
    currency: str = "ETB"
