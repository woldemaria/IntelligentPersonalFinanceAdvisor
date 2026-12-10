
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class DashboardFinancialSummary(BaseModel):
    monthly_income: Decimal = Field(default=Decimal("0"), ge=0)
    monthly_expenses: Decimal = Field(default=Decimal("0"), ge=0)
    monthly_balance: Decimal = Decimal("0")
    savings_rate: Decimal = Field(default=Decimal("0"), ge=0)
    total_savings: Decimal = Field(default=Decimal("0"), ge=0)


class DashboardBudgetSummary(BaseModel):
    total_budget: Decimal = Field(default=Decimal("0"), ge=0)
    total_spent: Decimal = Field(default=Decimal("0"), ge=0)
    remaining_budget: Decimal = Decimal("0")
    utilization_percentage: Decimal = Field(default=Decimal("0"), ge=0)
    active_budgets: int = Field(default=0, ge=0)
    exceeded_budgets: int = Field(default=0, ge=0)


class DashboardSavingsSummary(BaseModel):
    total_goals: int = Field(default=0, ge=0)
    total_target_amount: Decimal = Field(default=Decimal("0"), ge=0)
    total_saved_amount: Decimal = Field(default=Decimal("0"), ge=0)
    remaining_amount: Decimal = Decimal("0")
    completion_percentage: Decimal = Field(default=Decimal("0"), ge=0)


class DashboardDebtSummary(BaseModel):
    total_debts: int = Field(default=0, ge=0)
    total_outstanding: Decimal = Field(default=Decimal("0"), ge=0)
    total_paid: Decimal = Field(default=Decimal("0"), ge=0)


class DashboardTransactionSummary(BaseModel):
    total_transactions: int = Field(default=0, ge=0)
    income_transactions: int = Field(default=0, ge=0)
    expense_transactions: int = Field(default=0, ge=0)


class DashboardFinancialHealth(BaseModel):
    score: Decimal = Field(default=Decimal("0"), ge=0, le=100)
    status: str = "unknown"
    recommendations_count: int = Field(default=0, ge=0)


class FinancialDashboardResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    reporting_date: date
    reporting_period: str

    financial_summary: DashboardFinancialSummary
    budget_summary: DashboardBudgetSummary
    savings_summary: DashboardSavingsSummary
    debt_summary: DashboardDebtSummary
    transaction_summary: DashboardTransactionSummary
    financial_health: DashboardFinancialHealth
