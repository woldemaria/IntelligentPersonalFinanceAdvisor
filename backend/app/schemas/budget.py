
from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from typing import Annotated


BudgetName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=2,
        max_length=150,
    ),
]


class BudgetBase(BaseModel):
    name: BudgetName

    description: str | None = Field(
        default=None,
        max_length=2000,
    )

    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2,
    )

    category_id: int | None = Field(
        default=None,
        gt=0,
    )

    currency: str = Field(
        default="ETB",
        min_length=3,
        max_length=3,
        pattern=r"^[A-Z]{3}$",
    )

    period: Literal[
        "daily",
        "weekly",
        "monthly",
        "yearly",
        "custom",
    ] = "monthly"

    start_date: date = Field(
        default_factory=date.today,
    )

    end_date: date


class BudgetCreate(BudgetBase):
    pass


class BudgetUpdate(BaseModel):
    name: BudgetName | None = None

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

    category_id: int | None = Field(
        default=None,
        gt=0,
    )

    currency: str | None = Field(
        default=None,
        min_length=3,
        max_length=3,
        pattern=r"^[A-Z]{3}$",
    )

    period: Literal[
        "daily",
        "weekly",
        "monthly",
        "yearly",
        "custom",
    ] | None = None

    start_date: date | None = None
    end_date: date | None = None
    is_active: bool | None = None


class BudgetResponse(BudgetBase):
    id: int
    user_id: int
    spent_amount: Decimal
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BudgetProgressResponse(BaseModel):
    budget_id: int
    budget_name: str
    allocated_amount: Decimal
    spent_amount: Decimal
    remaining_amount: Decimal
    percentage_used: float
    is_exceeded: bool
    currency: str
