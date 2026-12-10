
from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class FinancialSimulationRequest(BaseModel):
    simulation_name: str = Field(
        min_length=2,
        max_length=150,
    )

    monthly_income: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2,
    )

    monthly_expenses: Decimal = Field(
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    monthly_savings: Decimal = Field(
        default=Decimal("0.00"),
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    additional_income: Decimal = Field(
        default=Decimal("0.00"),
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    additional_expenses: Decimal = Field(
        default=Decimal("0.00"),
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    duration_months: int = Field(
        default=12,
        ge=1,
        le=600,
    )

    annual_interest_rate: Decimal = Field(
        default=Decimal("0.00"),
        ge=0,
        le=100,
        max_digits=5,
        decimal_places=2,
    )

    currency: str = Field(
        default="ETB",
        min_length=3,
        max_length=3,
        pattern=r"^[A-Z]{3}$",
    )

    @model_validator(mode="after")
    def validate_savings(self):
        available_income = self.monthly_income + self.additional_income
        available_expenses = self.monthly_expenses + self.additional_expenses

        if self.monthly_savings > available_income - available_expenses:
            raise ValueError(
                "Monthly savings cannot exceed the available monthly balance."
            )

        return self


class BudgetSimulationRequest(BaseModel):
    monthly_income: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2,
    )

    budget_allocations: dict[str, Decimal] = Field(
        min_length=1,
    )

    currency: str = "ETB"

    @model_validator(mode="after")
    def validate_allocations(self):
        for category, amount in self.budget_allocations.items():
            if not category.strip():
                raise ValueError("Budget category cannot be empty.")

            if amount < 0:
                raise ValueError(
                    f"Budget allocation for '{category}' cannot be negative."
                )

        total_allocated = sum(
            self.budget_allocations.values(),
            Decimal("0.00"),
        )

        if total_allocated > self.monthly_income:
            raise ValueError(
                "Total budget allocations cannot exceed monthly income."
            )

        return self


class SimulationResult(BaseModel):
    simulation_name: str
    initial_balance: Decimal
    projected_balance: Decimal
    total_projected_income: Decimal
    total_projected_expenses: Decimal
    total_projected_savings: Decimal
    duration_months: int
    currency: str = "ETB"


class FinancialSimulationResponse(BaseModel):
    id: int | None = None
    simulation_name: str
    starting_date: date
    ending_date: date

    initial_monthly_balance: Decimal
    projected_monthly_balance: Decimal

    projected_total_income: Decimal
    projected_total_expenses: Decimal
    projected_total_savings: Decimal

    financial_status: Literal[
        "healthy",
        "stable",
        "at_risk",
    ]

    recommendations: list[str] = Field(default_factory=list)

    currency: str = "ETB"

    model_config = ConfigDict(from_attributes=True)


class BudgetOptimizationSimulation(BaseModel):
    monthly_income: Decimal = Field(gt=0)
    current_allocations: dict[str, Decimal]
    optimized_allocations: dict[str, Decimal]
    expected_savings: Decimal
    improvement_percentage: Decimal
    recommendations: list[str] = Field(default_factory=list)
    currency: str = "ETB"
