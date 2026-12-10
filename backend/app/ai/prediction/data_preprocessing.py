
from calendar import monthrange
from datetime import date
from decimal import Decimal
from typing import Any

from sqlalchemy.orm import Session

from app.models.transaction import Transaction


def _month_start(value: date) -> date:
    """Return the first day of the given month."""
    return date(value.year, value.month, 1)


def _shift_month(value: date, offset: int) -> date:
    """Move a date by a number of calendar months."""
    month_index = value.year * 12 + value.month - 1 + offset
    year, month_zero_based = divmod(month_index, 12)
    return date(year, month_zero_based + 1, 1)


def get_monthly_expense_history(
    db: Session,
    user_id: int,
    months: int = 24,
    reference_date: date | None = None,
    include_current_month: bool = False,
) -> list[dict[str, Any]]:
    """
    Return chronological monthly expense totals for one user.

    Missing months are included with a zero amount.

    By default, the current incomplete month is excluded so that
    partial-month spending does not distort model training.
    """
    if user_id <= 0:
        raise ValueError("user_id must be greater than zero.")

    if months < 1:
        raise ValueError("months must be at least 1.")

    reference_date = reference_date or date.today()
    current_month = _month_start(reference_date)

    if include_current_month:
        end_date = _shift_month(current_month, 1)
        start_date = _shift_month(end_date, -months)
    else:
        end_date = current_month
        start_date = _shift_month(current_month, -months)

    transactions = (
        db.query(Transaction.transaction_date, Transaction.amount)
        .filter(
            Transaction.user_id == user_id,
            Transaction.transaction_type == "expense",
            Transaction.transaction_date >= start_date,
            Transaction.transaction_date < end_date,
        )
        .order_by(Transaction.transaction_date.asc())
        .all()
    )

    monthly_totals: dict[str, Decimal] = {}

    cursor = start_date
    while cursor < end_date:
        monthly_totals[cursor.strftime("%Y-%m")] = Decimal("0.00")
        cursor = _shift_month(cursor, 1)

    for transaction_date, amount in transactions:
        month_key = transaction_date.strftime("%Y-%m")
        monthly_totals[month_key] += Decimal(str(amount))

    return [
        {
            "year": int(month_key[:4]),
            "month": int(month_key[5:7]),
            "period": month_key,
            "total_expenses": total.quantize(Decimal("0.01")),
        }
        for month_key, total in sorted(monthly_totals.items())
    ]


def prepare_monthly_expense_dataset(
    db: Session,
    user_id: int,
    months: int = 24,
    reference_date: date | None = None,
) -> list[dict[str, Any]]:
    """
    Prepare completed monthly expense history for prediction.

    Returns chronological records suitable for feature engineering.
    """
    return get_monthly_expense_history(
        db=db,
        user_id=user_id,
        months=months,
        reference_date=reference_date,
        include_current_month=False,
    )
