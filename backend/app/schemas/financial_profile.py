
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class FinancialProfileBase(BaseModel):
    monthly_income: Decimal = Field(
        default=Decimal("0.00"),
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    monthly_expenses: Decimal = Field(
        default=Decimal("0.00"),
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    total_savings: Decimal = Field(
        default=Decimal("0.00"),
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    risk_tolerance: Literal[
        "low",
        "medium",
        "high",
    ] = "medium"

    financial_goals: str | None = Field(
        default=None,
        max_length=5000,
    )

    employment_status: str | None = Field(
        default=None,
        max_length=100,
    )

    currency: str = Field(
        default="ETB",
        min_length=3,
        max_length=3,
        pattern=r"^[A-Z]{3}$",
    )


class FinancialProfileCreate(FinancialProfileBase):
    pass


class FinancialProfileUpdate(BaseModel):
    monthly_income: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    monthly_expenses: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    total_savings: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    risk_tolerance: Literal[
        "low",
        "medium",
        "high",
    ] | None = None

    financial_goals: str | None = Field(
        default=None,
        max_length=5000,
    )

    employment_status: str | None = Field(
        default=None,
        max_length=100,
    )

    currency: str | None = Field(
        default=None,
        min_length=3,
        max_length=3,
        pattern=r"^[A-Z]{3}$",
    )


class FinancialProfileResponse(FinancialProfileBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FinancialHealthSnapshot(BaseModel):
    monthly_income: Decimal
    monthly_expenses: Decimal
    monthly_balance: Decimal
    total_savings: Decimal
    savings_rate: Decimal
    risk_tolerance: Literal[
        "low",
        "medium",
        "high",
    ]
    currency: str

