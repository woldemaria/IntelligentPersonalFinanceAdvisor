from datetime import date, timedelta
from decimal import Decimal
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.budget import Budget


def simulate_savings_projection(
    db: Session,
    user_id: int,
    monthly_saving: Decimal,
    months: int,
) -> list[dict]:
    """Project savings growth over a number of months."""

    if months <= 0:
        raise ValueError("Months must be greater than zero.")

    projection = []
    balance = Decimal("0.00")

    for month in range(1, months + 1):
        balance += monthly_saving
        projection.append(
            {
                "month": month,
                "cumulative_savings": balance,
            }
        )

    return projection


def simulate_debt_repayment(
    principal: Decimal,
    monthly_payment: Decimal,
    annual_interest_rate: Decimal,
    max_months: int = 360,
) -> dict:
    """Simulate debt repayment schedule."""

    if principal <= 0:
        raise ValueError("Principal must be greater than zero.")
    if monthly_payment <= 0:
        raise ValueError("Monthly payment must be greater than zero.")

    balance = principal
    months = 0
    total_paid = Decimal("0.00")
    monthly_rate = annual_interest_rate / Decimal("12") / Decimal("100")

    while balance > 0 and months < max_months:
        interest = balance * monthly_rate
        payment = min(monthly_payment, balance + interest)
        balance = balance + interest - payment
        total_paid += payment
        months += 1

        if balance <= 0:
            balance = Decimal("0.00")
            break

    return {
        "months_to_payoff": months,
        "total_paid": total_paid,
        "remaining_balance": balance,
    }


def simulate_budget_scenario(
    db: Session,
    user_id: int,
    expense_reduction_percent: Decimal,
    months: int = 1,
) -> dict:
    """Estimate savings from reducing expenses by a percentage."""

    if expense_reduction_percent < 0 or expense_reduction_percent > 100:
        raise ValueError("Reduction percent must be between 0 and 100.")

    summary_query = db.query(Transaction).filter(
        Transaction.user_id == user_id,
        Transaction.transaction_type == "expense",
    )

    total_expenses = sum(
        (Decimal(str(t.amount)) for t in summary_query.all()),
        Decimal("0.00"),
    )

    monthly_savings = total_expenses * (expense_reduction_percent / Decimal("100"))
    projected_savings = monthly_savings * Decimal(str(months))

    return {
        "total_expenses": total_expenses,
        "reduction_percent": expense_reduction_percent,
        "monthly_savings": monthly_savings,
        "projected_savings": projected_savings,
        "months": months,
    }
