
from calendar import monthrange
from datetime import date
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.financial_profile import FinancialProfile
from app.models.savings_goal import SavingsGoal


ZERO = Decimal("0.00")


def _decimal(value) -> Decimal:
    if value is None:
        return ZERO

    return Decimal(str(value))


def get_monthly_financial_metrics(
    db: Session,
    user_id: int,
    reference_date: date | None = None,
) -> dict:
    """
    Calculate financial metrics for the reference month.

    Uses actual transaction records and the user's financial profile.
    Does not interpret savings goal balances as monthly contributions.
    """

    if user_id <= 0:
        raise ValueError("A valid user ID is required.")

    reference_date = reference_date or date.today()

    month_start = reference_date.replace(day=1)

    last_day = monthrange(
        reference_date.year,
        reference_date.month,
    )[1]

    month_end = reference_date.replace(day=last_day)

    transactions = (
        db.query(
            Transaction.transaction_type,
            func.sum(Transaction.amount),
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

    monthly_transaction_income = ZERO
    monthly_transaction_expenses = ZERO
    monthly_transaction_count = 0

    for transaction_type, total_amount, count in transactions:
        amount = _decimal(total_amount)

        monthly_transaction_count += count

        if transaction_type == "income":
            monthly_transaction_income = amount

        elif transaction_type == "expense":
            monthly_transaction_expenses = amount

    profile = (
        db.query(FinancialProfile)
        .filter(
            FinancialProfile.user_id == user_id,
        )
        .first()
    )

    profile_income = (
        _decimal(profile.monthly_income)
        if profile
        else None
    )

    profile_expenses = (
        _decimal(profile.monthly_expenses)
        if profile
        else None
    )

    profile_savings = (
        _decimal(profile.total_savings)
        if profile
        else None
    )

    # Prefer actual monthly transactions when available.
    # Otherwise use the user's financial profile.
    monthly_income = (
        monthly_transaction_income
        if monthly_transaction_count > 0
        and monthly_transaction_income > ZERO
        else profile_income
    )

    monthly_expenses = (
        monthly_transaction_expenses
        if monthly_transaction_count > 0
        and monthly_transaction_expenses > ZERO
        else profile_expenses
    )

    monthly_balance = None

    if monthly_income is not None and monthly_expenses is not None:
        monthly_balance = monthly_income - monthly_expenses

    savings_rate = None

    if monthly_income is not None and monthly_income > ZERO:
        if monthly_balance is not None:
            savings_rate = monthly_balance / monthly_income

    savings_goal_total = (
        db.query(func.sum(SavingsGoal.saved_amount))
        .filter(
            SavingsGoal.user_id == user_id,
            SavingsGoal.status.in_(["active", "completed"]),
        )
        .scalar()
    )

    savings_goal_total = _decimal(savings_goal_total)

    total_savings = (
        profile_savings
        if profile_savings is not None
        else savings_goal_total
    )

    return {
        "reference_month": reference_date.strftime("%Y-%m"),
        "monthly_income": monthly_income,
        "monthly_expenses": monthly_expenses,
        "monthly_balance": monthly_balance,
        "monthly_savings_rate": savings_rate,
        "total_savings": total_savings,
        "monthly_transaction_count": monthly_transaction_count,
        "has_financial_profile": profile is not None,
        "has_monthly_transactions": monthly_transaction_count > 0,
        "savings_goal_balance": savings_goal_total,
    }
