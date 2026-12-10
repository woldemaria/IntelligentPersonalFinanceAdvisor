
from calendar import monthrange
from datetime import date
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.ai.financial_health.health_score import calculate_health_score
from app.models.transaction import Transaction
from app.services.budget_service import get_total_budget_summary
from app.services.debt_service import get_debt_summary
from app.services.financial_metrics_service import (
    get_monthly_financial_metrics,
)
from app.services.savings_service import get_savings_summary


ZERO = Decimal("0.00")
HUNDRED = Decimal("100.00")


def _decimal(value) -> Decimal:
    """Safely convert a value to Decimal."""
    if value is None:
        return ZERO

    return Decimal(str(value))


def _percentage(part: Decimal, total: Decimal) -> Decimal:
    """Calculate a percentage without dividing by zero."""
    if total <= ZERO:
        return ZERO

    return (part / total) * HUNDRED


def get_financial_dashboard(
    db: Session,
    user_id: int,
    reporting_date: date | None = None,
) -> dict:
    """
    Generate a complete financial dashboard for one user.

    Financial metrics and transaction counts use the reporting month.
    Budget, savings, and debt summaries represent the user's current records.
    """

    if user_id <= 0:
        raise ValueError("A valid user ID is required.")

    reporting_date = reporting_date or date.today()

    month_start = reporting_date.replace(day=1)
    last_day = monthrange(
        reporting_date.year,
        reporting_date.month,
    )[1]
    month_end = reporting_date.replace(day=last_day)

    # ---------------------------------------------------------
    # 1. Monthly financial metrics
    # ---------------------------------------------------------

    monthly_metrics = get_monthly_financial_metrics(
        db=db,
        user_id=user_id,
        reference_date=reporting_date,
    )

    monthly_income = _decimal(
        monthly_metrics.get("monthly_income")
    )
    monthly_expenses = _decimal(
        monthly_metrics.get("monthly_expenses")
    )
    monthly_balance = _decimal(
        monthly_metrics.get("monthly_balance")
    )
    total_savings = _decimal(
        monthly_metrics.get("total_savings")
    )

    savings_rate_ratio = _decimal(
        monthly_metrics.get("monthly_savings_rate")
    )

    # The dashboard displays savings rate as a percentage.
    savings_rate_percentage = savings_rate_ratio * HUNDRED

    financial_summary = {
        "monthly_income": monthly_income,
        "monthly_expenses": monthly_expenses,
        "monthly_balance": monthly_balance,
        "savings_rate": savings_rate_percentage,
        "total_savings": total_savings,
    }

    # ---------------------------------------------------------
    # 2. Budget summary
    # ---------------------------------------------------------

    budget_data = get_total_budget_summary(
        db=db,
        user_id=user_id,
    )

    total_budget = _decimal(
        budget_data.get("total_budget")
    )
    total_spent = _decimal(
        budget_data.get("total_spent")
    )
    remaining_budget = _decimal(
        budget_data.get("total_remaining")
    )

    active_budgets = int(
        budget_data.get("total_budgets", 0)
    )

    exceeded_budgets = int(
        budget_data.get("exceeded_budgets", 0)
    )

    budget_utilization = _percentage(
        total_spent,
        total_budget,
    )

    budget_summary = {
        "total_budget": total_budget,
        "total_spent": total_spent,
        "remaining_budget": remaining_budget,
        "utilization_percentage": budget_utilization,
        "active_budgets": active_budgets,
        "exceeded_budgets": exceeded_budgets,
    }

    # ---------------------------------------------------------
    # 3. Savings summary
    # ---------------------------------------------------------

    savings_data = get_savings_summary(
        db=db,
        user_id=user_id,
    )

    total_goals = int(
        savings_data.get("total_goals", 0)
    )

    total_target_amount = _decimal(
        savings_data.get("total_target")
    )

    total_saved_amount = _decimal(
        savings_data.get("total_saved")
    )

    remaining_savings = _decimal(
        savings_data.get("total_remaining")
    )

    completion_percentage = _percentage(
        total_saved_amount,
        total_target_amount,
    )

    # Do not display goal completion above 100%.
    completion_percentage = min(
        completion_percentage,
        HUNDRED,
    )

    savings_summary = {
        "total_goals": total_goals,
        "total_target_amount": total_target_amount,
        "total_saved_amount": total_saved_amount,
        "remaining_amount": remaining_savings,
        "completion_percentage": completion_percentage,
    }

    # ---------------------------------------------------------
    # 4. Debt summary
    # ---------------------------------------------------------

    debt_data = get_debt_summary(
        db=db,
        user_id=user_id,
    )

    total_debts = int(
        debt_data.get("total_debts", 0)
    )

    total_outstanding = _decimal(
        debt_data.get("total_outstanding")
    )

    total_paid = _decimal(
        debt_data.get("total_repaid")
    )

    debt_summary = {
        "total_debts": total_debts,
        "total_outstanding": total_outstanding,
        "total_paid": total_paid,
    }

    # ---------------------------------------------------------
    # 5. Monthly transaction summary
    # ---------------------------------------------------------

    transaction_counts = (
        db.query(
            Transaction.transaction_type,
            func.count(Transaction.id),
        )
        .filter(
            Transaction.user_id == user_id,
            Transaction.transaction_date >= month_start,
            Transaction.transaction_date <= month_end,
        )
        .group_by(Transaction.transaction_type)
        .all()
    )

    income_transactions = 0
    expense_transactions = 0

    for transaction_type, count in transaction_counts:
        if transaction_type == "income":
            income_transactions = count

        elif transaction_type == "expense":
            expense_transactions = count

    total_transactions = (
        income_transactions + expense_transactions
    )

    transaction_summary = {
        "total_transactions": total_transactions,
        "income_transactions": income_transactions,
        "expense_transactions": expense_transactions,
    }

    # ---------------------------------------------------------
    # 6. Financial health
    # ---------------------------------------------------------

    health_result = calculate_health_score(
        total_income=monthly_income,
        total_expenses=monthly_expenses,
        total_savings=total_savings,
        total_debt=total_outstanding,
    )

    financial_health = {
        "score": Decimal(
            str(health_result.get("score", 0))
        ),
        "status": health_result.get(
            "rating",
            "unknown",
        ),
        # Recommendation generation is not triggered here.
        "recommendations_count": 0,
    }

    # ---------------------------------------------------------
    # 7. Complete dashboard response
    # ---------------------------------------------------------

    return {
        "user_id": user_id,
        "reporting_date": reporting_date,
        "reporting_period": reporting_date.strftime("%Y-%m"),
        "financial_summary": financial_summary,
        "budget_summary": budget_summary,
        "savings_summary": savings_summary,
        "debt_summary": debt_summary,
        "transaction_summary": transaction_summary,
        "financial_health": financial_health,
    }
