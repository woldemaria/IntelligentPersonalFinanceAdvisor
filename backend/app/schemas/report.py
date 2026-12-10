
from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ReportDateRange(BaseModel):
    start_date: date
    end_date: date

    def model_post_init(self, __context):
        if self.end_date < self.start_date:
            raise ValueError(
                "End date cannot be earlier than start date."
            )


class CategoryBreakdown(BaseModel):
    category_id: int | None
    category_name: str
    category_type: Literal["income", "expense"]
    total_amount: Decimal = Field(ge=0)
    transaction_count: int = Field(ge=0)
    percentage: Decimal = Field(ge=0, le=100)


class MonthlyFinancialSummary(BaseModel):
    year: int = Field(ge=2000, le=2100)
    month: int = Field(ge=1, le=12)
    total_income: Decimal = Field(ge=0)
    total_expenses: Decimal = Field(ge=0)
    net_balance: Decimal
    savings_rate: Decimal
    transaction_count: int = Field(ge=0)
    currency: str = "ETB"


class FinancialReportResponse(BaseModel):
    start_date: date
    end_date: date

    total_income: Decimal = Field(ge=0)
    total_expenses: Decimal = Field(ge=0)
    net_balance: Decimal

    total_savings: Decimal = Field(ge=0)
    savings_rate: Decimal

    income_transaction_count: int = Field(ge=0)
    expense_transaction_count: int = Field(ge=0)

    category_breakdown: list[CategoryBreakdown]

    currency: str = "ETB"


class SpendingTrendPoint(BaseModel):
    period: str
    income: Decimal = Field(ge=0)
    expenses: Decimal = Field(ge=0)
    balance: Decimal


class SpendingTrendResponse(BaseModel):
    period_type: Literal["daily", "weekly", "monthly", "yearly"]
    data: list[SpendingTrendPoint]
    currency: str = "ETB"


class ReportExportRequest(BaseModel):
    start_date: date
    end_date: date

    report_type: Literal[
        "full",
        "income",
        "expenses",
        "savings",
        "category_breakdown",
    ] = "full"

    file_format: Literal["pdf", "csv", "xlsx"] = "pdf"

    include_charts: bool = True


class ReportSummary(BaseModel):
    report_title: str
    generated_at: date
    period_start: date
    period_end: date
    total_income: Decimal
    total_expenses: Decimal
    net_balance: Decimal
    currency: str = "ETB"

    model_config = ConfigDict(from_attributes=True)
