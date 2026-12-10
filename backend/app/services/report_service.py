from datetime import date
from decimal import Decimal
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.budget import Budget
from app.models.savings_goal import SavingsGoal
from app.models.debt import Debt


def get_financial_summary(
    db: Session,
    user_id: int,
    start_date: date | None = None,
    end_date: date | None = None,
) -> dict:
    """Build an income/expense/net summary for a user."""

    query = db.query(Transaction).filter(Transaction.user_id == user_id)

    if start_date is not None:
        query = query.filter(Transaction.transaction_date >= start_date)
    if end_date is not None:
        query = query.filter(Transaction.transaction_date <= end_date)

    transactions = query.all()

    total_income = Decimal("0.00")
    total_expenses = Decimal("0.00")

    for transaction in transactions:
        amount = Decimal(str(transaction.amount))
        if transaction.transaction_type == "income":
            total_income += amount
        elif transaction.transaction_type == "expense":
            total_expenses += amount

    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "net_balance": total_income - total_expenses,
        "transaction_count": len(transactions),
    }


def get_budget_report(
    db: Session,
    user_id: int,
) -> list[dict]:
    """Summarize budget utilization for a user."""

    budgets = (
        db.query(Budget)
        .filter(Budget.user_id == user_id)
        .all()
    )

    report = []

    for budget in budgets:
        spent = Decimal(str(budget.spent_amount))
        amount = Decimal(str(budget.amount))
        remaining = amount - spent
        utilization = (
            (spent / amount * Decimal("100")) if amount > 0 else Decimal("0.00")
        )

        report.append(
            {
                "budget_id": budget.id,
                "name": budget.name,
                "amount": amount,
                "spent": spent,
                "remaining": remaining,
                "utilization_percent": utilization,
                "is_over_budget": spent > amount,
            }
        )

    return report


def get_savings_report(
    db: Session,
    user_id: int,
) -> list[dict]:
    """Summarize savings goal progress for a user."""

    goals = (
        db.query(SavingsGoal)
        .filter(SavingsGoal.user_id == user_id)
        .all()
    )

    report = []

    for goal in goals:
        current = Decimal(str(goal.current_amount))
        target = Decimal(str(goal.target_amount))
        remaining = target - current
        progress = (
            (current / target * Decimal("100")) if target > 0 else Decimal("0.00")
        )

        report.append(
            {
                "goal_id": goal.id,
                "name": goal.name,
                "target_amount": target,
                "current_amount": current,
                "remaining_amount": remaining,
                "progress_percent": progress,
                "is_completed": current >= target,
            }
        )

    return report


def get_debt_report(
    db: Session,
    user_id: int,
) -> list[dict]:
    """Summarize outstanding debt for a user."""

    debts = (
        db.query(Debt)
        .filter(Debt.user_id == user_id)
        .all()
    )

    report = []

    for debt in debts:
        balance = Decimal(str(debt.outstanding_balance))
        interest_rate = Decimal(str(debt.interest_rate))

        report.append(
            {
                "debt_id": debt.id,
                "name": debt.name,
                "outstanding_balance": balance,
                "interest_rate": interest_rate,
                "due_date": debt.due_date,
            }
        )

    return report
