from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


PriorityLevel = Literal["critical", "high", "medium", "low"]
class MonthlyFinancialMetricsResponse(BaseModel):
    reference_month: str
    monthly_income: Decimal | None = None
    monthly_expenses: Decimal | None = None
    monthly_balance: Decimal | None = None
    monthly_savings_rate: Decimal | None = None
    total_savings: Decimal
    monthly_transaction_count: int
    has_financial_profile: bool
    has_monthly_transactions: bool
    savings_goal_balance: Decimal

class FinancialSnapshotResponse(BaseModel):
    total_income: Decimal
    total_expenses: Decimal
    net_balance: Decimal
    transaction_count: int

    total_budget: Decimal
    total_budget_spent: Decimal
    total_budget_remaining: Decimal
    budget_utilization: Decimal | None = None

    total_saved: Decimal
    total_savings_goals: int
    active_savings_goals: int

    total_outstanding_debt: Decimal
    active_debts: int

    model_config = ConfigDict(from_attributes=True)


class FinancialRiskResponse(BaseModel):
    category: str
    priority: PriorityLevel
    title: str
    description: str
    recommended_action: str
    rule: str | None = None
    financial_guidance: Any = None


class RiskAssessmentResponse(BaseModel):
    risk_level: PriorityLevel
    total_risks: int
    risks: list[FinancialRiskResponse] = Field(default_factory=list)
    has_financial_risks: bool


class FinancialRecommendationItemResponse(BaseModel):
    category: str
    priority: PriorityLevel
    title: str
    description: str
    recommended_action: str
    rule: str | None = None
    supporting_guidance: Any = None


class SuggestedActionResponse(BaseModel):
    category: str
    action: str


class FinancialRecommendationResponse(BaseModel):
    user_id: int
    reporting_period: str

    financial_snapshot: FinancialSnapshotResponse
    risk_assessment: RiskAssessmentResponse
    monthly_metrics: MonthlyFinancialMetricsResponse
    total_recommendations: int
    recommendations: list[FinancialRecommendationItemResponse] = Field(
        default_factory=list
    )
    suggested_actions: list[SuggestedActionResponse] = Field(
        default_factory=list
    )

    model_config = ConfigDict(from_attributes=True)

