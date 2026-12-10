from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.recurring_transaction import RecurringTransaction
from app.models.transaction import Transaction
from app.services.recurring_transaction_service import (
    calculate_next_due_date,
    get_due_recurring_transactions,
)
from app.services.transaction_service import (
    _update_matching_budgets,
    validate_category,
)


def _advance_recurring_schedule(
    recurring_transaction: RecurringTransaction,
    processed_date: date,
) -> date | None:
    """
    Advance a recurring schedule after its occurrence is processed.

    Returns the next due date, or None if the schedule has ended.
    """

    next_due_date = calculate_next_due_date(
        current_date=processed_date,
        frequency=recurring_transaction.frequency,
    )

    if (
        recurring_transaction.end_date is not None
        and next_due_date > recurring_transaction.end_date
    ):
        recurring_transaction.is_active = False
        return None

    recurring_transaction.next_due_date = next_due_date
    return next_due_date


def process_recurring_transaction(
    db: Session,
    recurring_transaction: RecurringTransaction,
    processing_date: date | None = None,
) -> dict[str, Any]:
    """
    Process one due recurring transaction.

    Transaction creation, budget updates, and schedule advancement
    are committed together. A unique occurrence index prevents
    duplicate transactions for the same schedule and due date.
    """

    today = processing_date or date.today()

    # Reload the schedule so we process its latest database state.
    schedule = (
        db.query(RecurringTransaction)
        .filter(
            RecurringTransaction.id == recurring_transaction.id
        )
        .with_for_update()
        .one_or_none()
    )

    if schedule is None:
        return {
            "success": False,
            "message": "Recurring transaction was not found.",
            "transaction_id": None,
        }

    if not schedule.is_active:
        return {
            "success": False,
            "message": "Recurring transaction is inactive.",
            "transaction_id": None,
        }

    if schedule.next_due_date > today:
        return {
            "success": False,
            "message": "Recurring transaction is not due yet.",
            "transaction_id": None,
        }

    occurrence_date = schedule.next_due_date

    if (
        schedule.end_date is not None
        and occurrence_date > schedule.end_date
    ):
        schedule.is_active = False
        db.commit()

        return {
            "success": False,
            "message": "Recurring transaction has expired.",
            "transaction_id": None,
        }

    try:
        # Protect against a previously created occurrence.
        existing_transaction = (
            db.query(Transaction)
            .filter(
                Transaction.recurring_transaction_id == schedule.id,
                Transaction.recurring_occurrence_date == occurrence_date,
            )
            .one_or_none()
        )

        if existing_transaction is not None:
            next_due_date = _advance_recurring_schedule(
                recurring_transaction=schedule,
                processed_date=occurrence_date,
            )

            schedule.last_processed_at = datetime.now(timezone.utc)

            db.commit()

            return {
                "success": False,
                "message": (
                    "This recurring occurrence already exists. "
                    "The schedule has been synchronized."
                ),
                "transaction_id": existing_transaction.id,
                "processed_date": occurrence_date.isoformat(),
                "next_due_date": (
                    next_due_date.isoformat()
                    if next_due_date is not None
                    else None
                ),
            }

        # Validate that the selected category exists and matches
        # the transaction type.
        validate_category(
            db=db,
            category_id=schedule.category_id,
            transaction_type=schedule.transaction_type,
        )

        # Create the transaction without calling create_transaction(),
        # because that service commits internally.
        transaction = Transaction(
            user_id=schedule.user_id,
            category_id=schedule.category_id,
            recurring_transaction_id=schedule.id,
            recurring_occurrence_date=occurrence_date,
            title=schedule.title,
            description=schedule.description,
            amount=Decimal(str(schedule.amount)),
            transaction_type=schedule.transaction_type,
            transaction_date=occurrence_date,
            currency=schedule.currency,
        )

        db.add(transaction)
        db.flush()

        # Keep the same budget behavior as ordinary expense creation.
        if transaction.transaction_type == "expense":
            _update_matching_budgets(
                db=db,
                user_id=schedule.user_id,
                category_id=transaction.category_id,
                transaction_date=transaction.transaction_date,
                amount=Decimal(str(transaction.amount)),
            )

        # Advance the schedule in the same database transaction.
        next_due_date = _advance_recurring_schedule(
            recurring_transaction=schedule,
            processed_date=occurrence_date,
        )

        schedule.last_processed_at = datetime.now(timezone.utc)

        # One commit for transaction + budget updates + schedule.
        db.commit()

        db.refresh(transaction)
        db.refresh(schedule)

        return {
            "success": True,
            "message": "Recurring transaction processed successfully.",
            "transaction_id": transaction.id,
            "processed_date": occurrence_date.isoformat(),
            "next_due_date": (
                schedule.next_due_date.isoformat()
                if schedule.is_active
                else None
            ),
        }

    except IntegrityError:
        db.rollback()

        # A concurrent worker may have inserted this same occurrence.
        existing_transaction = (
            db.query(Transaction)
            .filter(
                Transaction.recurring_transaction_id
                == recurring_transaction.id,
                Transaction.recurring_occurrence_date
                == occurrence_date,
            )
            .one_or_none()
        )

        if existing_transaction is not None:
            return {
                "success": False,
                "message": "This recurring occurrence was already processed.",
                "transaction_id": existing_transaction.id,
                "processed_date": occurrence_date.isoformat(),
                "next_due_date": None,
            }

        raise

    except Exception:
        db.rollback()
        raise


def process_due_recurring_transactions(
    db: Session,
    processing_date: date | None = None,
) -> dict[str, Any]:
    """
    Process all active recurring transactions due on or before today.

    Each schedule is processed independently. A failure in one
    schedule does not stop the remaining schedules.
    """

    today = processing_date or date.today()

    due_transactions = get_due_recurring_transactions(
        db=db,
        current_date=today,
    )

    results = []
    successful = 0
    failed = 0

    for recurring_transaction in due_transactions:
        try:
            result = process_recurring_transaction(
                db=db,
                recurring_transaction=recurring_transaction,
                processing_date=today,
            )

            results.append({
                "recurring_transaction_id": recurring_transaction.id,
                **result,
            })

            if result["success"]:
                successful += 1

        except Exception as exc:
            db.rollback()
            failed += 1

            results.append({
                "recurring_transaction_id": recurring_transaction.id,
                "success": False,
                "message": str(exc),
                "transaction_id": None,
            })

    return {
        "processing_date": today.isoformat(),
        "total_due": len(due_transactions),
        "successful": successful,
        "failed": failed,
        "results": results,
    }
