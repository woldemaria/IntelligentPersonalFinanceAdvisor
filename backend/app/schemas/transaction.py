from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
)


TransactionTitle = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=2,
        max_length=150,
    ),
]


class TransactionBase(BaseModel):
    title: TransactionTitle

    description: str | None = Field(
        default=None,
        max_length=2000,
    )

    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2,
    )

    transaction_type: Literal["income", "expense"]

    category_id: int | None = Field(
        default=None,
        gt=0,
    )

    transaction_date: date = Field(
        default_factory=date.today,
    )

    payment_method: str | None = Field(
        default=None,
        max_length=50,
    )

    currency: str = Field(
        default="ETB",
        min_length=3,
        max_length=3,
        pattern=r"^[A-Z]{3}$",
    )


class TransactionCreate(TransactionBase):
    pass


class TransactionUpdate(BaseModel):
    title: TransactionTitle | None = None

    description: str | None = Field(
        default=None,
        max_length=2000,
    )

    amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=12,
        decimal_places=2,
    )

    transaction_type: Literal["income", "expense"] | None = None

    category_id: int | None = Field(
        default=None,
        gt=0,
    )

    transaction_date: date | None = None

    payment_method: str | None = Field(
        default=None,
        max_length=50,
    )

    currency: str | None = Field(
        default=None,
        min_length=3,
        max_length=3,
        pattern=r"^[A-Z]{3}$",
    )


class TransactionResponse(TransactionBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TransactionSummary(BaseModel):
    total_income: Decimal = Decimal("0.00")
    total_expenses: Decimal = Decimal("0.00")
    net_balance: Decimal = Decimal("0.00")
    transaction_count: int = 0
    currency: str = "ETB"
