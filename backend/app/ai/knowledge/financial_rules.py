
from decimal import Decimal, InvalidOperation
from typing import Any


HIGH_EXPENSE_RATIO = Decimal("0.90")
LOW_SAVINGS_RATIO = Decimal("0.10")
EMERGENCY_FUND_MONTHS = Decimal("3")
HIGH_BUDGET_UTILIZATION = Decimal("0.90")


def to_decimal(value: Any) -> Decimal | None:
    """Safely convert supported numeric values to Decimal."""

    if value is None:
        return None

    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return None


def evaluate_financial_rules(
    financial_data: dict[str, Any],
) -> list[dict[str, Any]]:
    """
    Evaluate financial conditions and generate actionable recommendations.

    Savings rate is evaluated from monthly_savings_rate.
    Emergency-fund coverage is evaluated against monthly expenses.
    """

    if not isinstance(financial_data, dict):
        raise ValueError("financial_data must be a dictionary.")

    recommendations: list[dict[str, Any]] = []

    total_income = to_decimal(financial_data.get("total_income"))
    total_expenses = to_decimal(financial_data.get("total_expenses"))
    total_saved = to_decimal(financial_data.get("total_saved"))
    total_outstanding = to_decimal(
        financial_data.get("total_outstanding")
    )
    budget_utilization = to_decimal(
        financial_data.get("budget_utilization")
    )

    monthly_income = to_decimal(
        financial_data.get("monthly_income")
    )
    monthly_expenses = to_decimal(
        financial_data.get("monthly_expenses")
    )
    monthly_savings_rate = to_decimal(
        financial_data.get("monthly_savings_rate")
    )

    # Rule 1: Expenses exceed income.
    if (
        total_income is not None
        and total_expenses is not None
        and total_income > 0
        and total_expenses > total_income
    ):
        recommendations.append({
            "category": "spending",
            "priority": "critical",
            "title": "Expenses exceed income",
            "message": (
                "Your recorded expenses are greater than your recorded "
                "income. This can create financial instability."
            ),
            "action": (
                "Review nonessential spending and identify expenses "
                "you can reduce."
            ),
            "rule": "expenses_exceed_income",
        })

    # Rule 2: High expense ratio.
    if (
        total_income is not None
        and total_expenses is not None
        and total_income > 0
        and total_expenses <= total_income
    ):
        expense_ratio = total_expenses / total_income

        if expense_ratio >= HIGH_EXPENSE_RATIO:
            recommendations.append({
                "category": "spending",
                "priority": "high",
                "title": "High expense ratio",
                "message": (
                    "Your recorded expenses consume at least 90% "
                    "of your recorded income."
                ),
                "action": (
                    "Review your spending categories and create "
                    "a realistic monthly spending limit."
                ),
                "rule": "high_expense_ratio",
            })

    # Rule 3: Low monthly savings rate.
    # Do not calculate savings rate from total savings balance.
    if monthly_savings_rate is not None:
        if monthly_savings_rate < LOW_SAVINGS_RATIO:
            recommendations.append({
                "category": "savings",
                "priority": "high",
                "title": "Low monthly savings rate",
                "message": (
                    "Your monthly savings rate is below 10%. "
                    "Your current income and expenses leave "
                    "limited room for savings."
                ),
                "action": (
                    "Review monthly expenses and establish "
                    "a realistic recurring savings target."
                ),
                "rule": "low_monthly_savings_rate",
            })

    # Rule 4: Emergency-fund coverage.
    # This uses total savings divided by monthly expenses.
    # It is a general expense-coverage estimate, not an
    # essential-expenses-only calculation.
    if (
        total_saved is not None
        and monthly_expenses is not None
        and total_saved >= 0
        and monthly_expenses > 0
    ):
        emergency_fund_target = (
            monthly_expenses * EMERGENCY_FUND_MONTHS
        )

        if total_saved < emergency_fund_target:
            recommendations.append({
                "category": "emergency_fund",
                "priority": "medium",
                "title": "Build your emergency fund",
                "message": (
                    "Your current recorded savings cover less "
                    "than three months of your monthly expenses."
                ),
                "action": (
                    "Gradually build an emergency reserve toward "
                    "three months of monthly expenses."
                ),
                "rule": "low_emergency_fund_coverage",
            })

    # Rule 5: Outstanding debt.
    if total_outstanding is not None and total_outstanding > 0:
        recommendations.append({
            "category": "debt",
            "priority": "medium",
            "title": "Outstanding debt detected",
            "message": (
                "You have outstanding debt that should be included "
                "in your financial plan."
            ),
            "action": (
                "Review interest rates and repayment schedules. "
                "Prioritize high-interest debt where appropriate."
            ),
            "rule": "outstanding_debt",
        })

    # Rule 6: High budget utilization.
    if budget_utilization is not None:
        if budget_utilization >= Decimal("1.00"):
            recommendations.append({
                "category": "budget",
                "priority": "critical",
                "title": "Budget limit reached or exceeded",
                "message": (
                    "Your recorded budget spending has reached "
                    "or exceeded the allocated budget."
                ),
                "action": (
                    "Review transactions and adjust spending "
                    "to prevent further budget overruns."
                ),
                "rule": "budget_exceeded",
            })

        elif budget_utilization >= HIGH_BUDGET_UTILIZATION:
            recommendations.append({
                "category": "budget",
                "priority": "high",
                "title": "Budget nearly exhausted",
                "message": (
                    "You have used at least 90% of your allocated budget."
                ),
                "action": (
                    "Monitor remaining expenses and avoid "
                    "unnecessary purchases."
                ),
                "rule": "high_budget_utilization",
            })

    return recommendations
