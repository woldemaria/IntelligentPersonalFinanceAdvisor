
from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
)
from typing import Annotated


GoalName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=2,
        max_length=150,
    ),
]


class SavingsGoalBase(BaseModel):
    name: GoalName

    description: str | None = Field(
        default=None,
        max_length=2000,
    )

    target_amount: Decimal = Field(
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

    target_date: date | None = None


class SavingsGoalCreate(SavingsGoalBase):
    pass


class SavingsGoalUpdate(BaseModel):
    name: GoalName | None = None

    description: str | None = Field(
        default=None,
        max_length=2000,
    )

    target_amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=12,
        decimal_places=2,
    )

    currency: str | None = Field(
        default=None,
        min_length=3,
        max_length=3,
        pattern=r"^[A-Z]{3}$",
    )

    target_date: date | None = None

    status: Literal[
        "active",
        "completed",
        "cancelled",
    ] | None = None


class SavingsDeposit(BaseModel):
    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2,
    )


class SavingsGoalResponse(SavingsGoalBase):
    id: int
    user_id: int
    saved_amount: Decimal
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SavingsGoalProgressResponse(BaseModel):
    goal_id: int
    goal_name: str
    target_amount: Decimal
    saved_amount: Decimal
    remaining_amount: Decimal
    progress_percentage: float
    is_completed: bool
    currency: str
