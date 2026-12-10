
from datetime import date, datetime
from decimal import Decimal
from typing import Literal, Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


DebtName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=2,
        max_length=150,
    ),
]


class DebtBase(BaseModel):
    name: DebtName

    description: str | None = Field(
        default=None,
        max_length=2000,
    )

    lender_name: str | None = Field(
        default=None,
        max_length=150,
    )

    principal_amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2,
    )

    interest_rate: Decimal = Field(
        default=Decimal("0.00"),
        ge=0,
        le=100,
        max_digits=5,
        decimal_places=2,
    )

    minimum_payment: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=12,
        decimal_places=2,
    )

    currency: str = Field(
        default="ETB",
        min_length=3,
        max_length=3,
        pattern=r"^[A-Z]{3}$",
    )

    start_date: date = Field(
        default_factory=date.today,
    )

    due_date: date | None = None


class DebtCreate(DebtBase):
    outstanding_balance: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2,
    )


class DebtUpdate(BaseModel):
    name: DebtName | None = None

    description: str | None = Field(
        default=None,
        max_length=2000,
    )

    lender_name: str | None = Field(
        default=None,
        max_length=150,
    )

    interest_rate: Decimal | None = Field(
        default=None,
        ge=0,
        le=100,
        max_digits=5,
        decimal_places=2,
    )

    minimum_payment: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=12,
        decimal_places=2,
    )

    outstanding_balance: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    due_date: date | None = None

    status: Literal[
        "active",
        "paid",
        "cancelled",
    ] | None = None


class DebtRepayment(BaseModel):
    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2,
    )


class DebtResponse(DebtBase):
    id: int
    user_id: int
    outstanding_balance: Decimal
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DebtSummaryResponse(BaseModel):
    debt_id: int
    debt_name: str
    principal_amount: Decimal
    outstanding_balance: Decimal
    amount_repaid: Decimal
    repayment_percentage: float
    interest_rate: Decimal
    currency: str
    is_paid: bool
