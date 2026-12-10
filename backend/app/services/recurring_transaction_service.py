
import calendar
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy.orm import Session

from app.models.recurring_transaction import RecurringTransaction
from app.schemas.recurring_transaction import (
    RecurringTransactionCreate,
    RecurringTransactionUpdate,
)
from app.services.transaction_service import validate_category


def calculate_next_due_date(
    current_date: date,
    frequency: str,
) -> date:
    """Calculate the next occurrence of a recurring transaction."""

    if frequency == "daily":
        from datetime import timedelta
        return current_date + timedelta(days=1)

    if frequency == "weekly":
        from datetime import timedelta
        return current_date + timedelta(weeks=1)

    if frequency == "monthly":
        year = current_date.year
        month = current_date.month + 1

        if month > 12:
            year += 1
            month = 1

        day = min(
            current_date.day,
            calendar.monthrange(year, month)[1],
        )

        return date(year, month, day)

    if frequency == "yearly":
        year = current_date.year + 1
        day = min(
            current_date.day,
            calendar.monthrange(year, current_date.month)[1],
        )

        return date(year, current_date.month, day)

    raise ValueError("Unsupported recurring transaction frequency.")


def _validate_recurring_dates(
    start_date: date,
    next_due_date: date,
    end_date: date | None,
) -> None:
    if next_due_date < start_date:
        raise ValueError(
            "Next due date cannot be earlier than start date."
        )

    if end_date is not None:
        if end_date < start_date:
            raise ValueError(
                "End date cannot be earlier than start date."
            )

        if next_due_date > end_date:
            raise ValueError(
                "Next due date cannot be later than end date."
            )


def create_recurring_transaction(
    db: Session,
    user_id: int,
    transaction_data: RecurringTransactionCreate,
) -> RecurringTransaction:
    """Create a recurring transaction for a specific user."""

    try:
        data = transaction_data.model_dump()

        validate_category(
            db=db,
            category_id=data["category_id"],
            transaction_type=data["transaction_type"],
        )

        _validate_recurring_dates(
            start_date=data["start_date"],
            next_due_date=data["next_due_date"],
            end_date=data["end_date"],
        )

        recurring_transaction = RecurringTransaction(
            user_id=user_id,
            **data,
        )

        db.add(recurring_transaction)
        db.commit()
        db.refresh(recurring_transaction)

        return recurring_transaction

    except Exception:
        db.rollback()
        raise


def get_recurring_transaction(
    db: Session,
    user_id: int,
    recurring_transaction_id: int,
) -> RecurringTransaction | None:
    """Retrieve a recurring transaction belonging to a user."""

    return (
        db.query(RecurringTransaction)
        .filter(
            RecurringTransaction.id == recurring_transaction_id,
            RecurringTransaction.user_id == user_id,
        )
        .first()
    )


def get_recurring_transactions(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    is_active: bool | None = None,
    transaction_type: str | None = None,
    frequency: str | None = None,
) -> list[RecurringTransaction]:
    """Retrieve recurring transactions with optional filters."""

    if skip < 0:
        raise ValueError("Skip cannot be negative.")

    if limit < 1 or limit > 500:
        raise ValueError("Limit must be between 1 and 500.")

    query = db.query(RecurringTransaction).filter(
        RecurringTransaction.user_id == user_id
    )

    if is_active is not None:
        query = query.filter(
            RecurringTransaction.is_active.is_(is_active)
        )

    if transaction_type is not None:
        query = query.filter(
            RecurringTransaction.transaction_type == transaction_type
        )

    if frequency is not None:
        query = query.filter(
            RecurringTransaction.frequency == frequency
        )

    return (
        query.order_by(
            RecurringTransaction.next_due_date.asc(),
            RecurringTransaction.id.asc(),
        )
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_recurring_transaction(
    db: Session,
    user_id: int,
    recurring_transaction_id: int,
    transaction_data: RecurringTransactionUpdate,
) -> RecurringTransaction | None:
    """Update a user's recurring transaction."""

    try:
        recurring_transaction = get_recurring_transaction(
            db=db,
            user_id=user_id,
            recurring_transaction_id=recurring_transaction_id,
        )

        if recurring_transaction is None:
            return None

        update_data = transaction_data.model_dump(
            exclude_unset=True
        )

        new_type = update_data.get(
            "transaction_type",
            recurring_transaction.transaction_type,
        )

        new_category_id = update_data.get(
            "category_id",
            recurring_transaction.category_id,
        )

        if (
            "category_id" in update_data
            or "transaction_type" in update_data
        ):
            validate_category(
                db=db,
                category_id=new_category_id,
                transaction_type=new_type,
            )

        start_date = update_data.get(
            "start_date",
            recurring_transaction.start_date,
        )

        next_due_date = update_data.get(
            "next_due_date",
            recurring_transaction.next_due_date,
        )

        end_date = update_data.get(
            "end_date",
            recurring_transaction.end_date,
        )

        _validate_recurring_dates(
            start_date=start_date,
            next_due_date=next_due_date,
            end_date=end_date,
        )

        for field, value in update_data.items():
            setattr(recurring_transaction, field, value)

        recurring_transaction.updated_at = datetime.now(
            timezone.utc
        )

        db.commit()
        db.refresh(recurring_transaction)

        return recurring_transaction

    except Exception:
        db.rollback()
        raise


def delete_recurring_transaction(
    db: Session,
    user_id: int,
    recurring_transaction_id: int,
) -> bool:
    """Delete a recurring transaction belonging to a user."""

    try:
        recurring_transaction = get_recurring_transaction(
            db=db,
            user_id=user_id,
            recurring_transaction_id=recurring_transaction_id,
        )

        if recurring_transaction is None:
            return False

        db.delete(recurring_transaction)
        db.commit()

        return True

    except Exception:
        db.rollback()
        raise


def toggle_recurring_transaction(
    db: Session,
    user_id: int,
    recurring_transaction_id: int,
    is_active: bool,
) -> RecurringTransaction | None:
    """Activate or deactivate a recurring transaction."""

    try:
        recurring_transaction = get_recurring_transaction(
            db=db,
            user_id=user_id,
            recurring_transaction_id=recurring_transaction_id,
        )

        if recurring_transaction is None:
            return None

        recurring_transaction.is_active = is_active
        recurring_transaction.updated_at = datetime.now(
            timezone.utc
        )

        db.commit()
        db.refresh(recurring_transaction)

        return recurring_transaction

    except Exception:
        db.rollback()
        raise


def get_due_recurring_transactions(
    db: Session,
    current_date: date | None = None,
    user_id: int | None = None,
) -> list[RecurringTransaction]:
    """Retrieve active recurring transactions that are due."""

    if current_date is None:
        current_date = date.today()

    query = db.query(RecurringTransaction).filter(
        RecurringTransaction.is_active.is_(True),
        RecurringTransaction.next_due_date <= current_date,
    )

    if user_id is not None:
        query = query.filter(
            RecurringTransaction.user_id == user_id
        )

    return (
        query.filter(
            (
                RecurringTransaction.end_date.is_(None)
            ) | (
                RecurringTransaction.end_date >= current_date
            )
        )
        .order_by(
            RecurringTransaction.next_due_date.asc()
        )
        .all()
    )


def get_recurring_transaction_summary(
    db: Session,
    user_id: int,
    currency: str = "ETB",
) -> dict[str, Any]:
    """Calculate recurring income and expenses as monthly equivalents."""

    transactions = (
        db.query(RecurringTransaction)
        .filter(
            RecurringTransaction.user_id == user_id,
            RecurringTransaction.currency == currency,
        )
        .all()
    )

    monthly_income = Decimal("0.00")
    monthly_expenses = Decimal("0.00")

    active_count = 0

    for transaction in transactions:
        if not transaction.is_active:
            continue

        active_count += 1

        amount = Decimal(str(transaction.amount))

        if transaction.frequency == "daily":
            monthly_amount = amount * Decimal("30")

        elif transaction.frequency == "weekly":
            monthly_amount = (
                amount * Decimal("52") / Decimal("12")
            )

        elif transaction.frequency == "monthly":
            monthly_amount = amount

        elif transaction.frequency == "yearly":
            monthly_amount = amount / Decimal("12")

        else:
            raise ValueError(
                "Unsupported recurring transaction frequency."
            )

        if transaction.transaction_type == "income":
            monthly_income += monthly_amount

        elif transaction.transaction_type == "expense":
            monthly_expenses += monthly_amount

    return {
        "total_recurring_transactions": len(transactions),
        "active_recurring_transactions": active_count,
        "inactive_recurring_transactions": (
            len(transactions) - active_count
        ),
        "monthly_recurring_income": monthly_income.quantize(
            Decimal("0.01")
        ),
        "monthly_recurring_expenses": monthly_expenses.quantize(
            Decimal("0.01")
        ),
        "currency": currency,
    }
