
from datetime import date
from decimal import Decimal
from calendar import monthrange

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.recurring_transaction import RecurringTransaction


def _monthly_amount(
    amount: Decimal,
    frequency: str,
) -> Decimal:
    amount = Decimal(str(amount))

    if frequency == "daily":
        return amount * Decimal("365") / Decimal("12")

    if frequency == "weekly":
        return amount * Decimal("52") / Decimal("12")

    if frequency == "monthly":
        return amount

    if frequency == "yearly":
        return amount / Decimal("12")

    raise ValueError(f"Unsupported frequency: {frequency}")


def get_recurring_financial_report(
    db: Session,
    user_id: int,
    currency: str = "ETB",
) -> dict:
    """
    Return recurring income and expense projections.

    Values represent monthly-equivalent amounts, not actual
    transactions already recorded in the transaction ledger.
    """

    schedules = (
        db.query(RecurringTransaction)
        .filter(
            RecurringTransaction.user_id == user_id,
            RecurringTransaction.currency == currency.upper(),
            RecurringTransaction.is_active.is_(True),
        )
        .all()
    )

    monthly_income = Decimal("0.00")
    monthly_expenses = Decimal("0.00")

    income_count = 0
    expense_count = 0

    for schedule in schedules:
        monthly_value = _monthly_amount(
            schedule.amount,
            schedule.frequency,
        )

        if schedule.transaction_type == "income":
            monthly_income += monthly_value
            income_count += 1

        elif schedule.transaction_type == "expense":
            monthly_expenses += monthly_value
            expense_count += 1

    monthly_income = monthly_income.quantize(Decimal("0.01"))
    monthly_expenses = monthly_expenses.quantize(Decimal("0.01"))

    return {
        "currency": currency.upper(),
        "active_schedules": len(schedules),
        "income_schedules": income_count,
        "expense_schedules": expense_count,
        "monthly_recurring_income": monthly_income,
        "monthly_recurring_expenses": monthly_expenses,
        "projected_monthly_balance": (
            monthly_income - monthly_expenses
        ).quantize(Decimal("0.01")),
    }


def get_recurring_financial_report_by_type(
    db: Session,
    user_id: int,
    transaction_type: str,
    currency: str = "ETB",
) -> dict:
    """
    Return recurring projections for income or expenses.
    """

    if transaction_type not in {"income", "expense"}:
        raise ValueError(
            "transaction_type must be income or expense."
        )

    schedules = (
        db.query(RecurringTransaction)
        .filter(
            RecurringTransaction.user_id == user_id,
            RecurringTransaction.transaction_type == transaction_type,
            RecurringTransaction.currency == currency.upper(),
            RecurringTransaction.is_active.is_(True),
        )
        .order_by(RecurringTransaction.next_due_date.asc())
        .all()
    )

    items = []

    total_monthly = Decimal("0.00")

    for schedule in schedules:
        monthly_value = _monthly_amount(
            schedule.amount,
            schedule.frequency,
        ).quantize(Decimal("0.01"))

        total_monthly += monthly_value

        items.append({
            "id": schedule.id,
            "title": schedule.title,
            "amount": Decimal(str(schedule.amount)),
            "currency": schedule.currency,
            "frequency": schedule.frequency,
            "monthly_equivalent": monthly_value,
            "next_due_date": schedule.next_due_date,
        })

    return {
        "transaction_type": transaction_type,
        "currency": currency.upper(),
        "schedule_count": len(items),
        "monthly_total": total_monthly.quantize(Decimal("0.01")),
        "schedules": items,
    }
