
from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.notification import Notification
from app.models.recurring_transaction import RecurringTransaction


def create_recurring_transaction_notification(
    db: Session,
    recurring_transaction: RecurringTransaction,
    notification_type: str,
    message: str,
) -> Notification:
    """
    Create a notification associated with a recurring transaction.
    """

    if notification_type not in {
        "recurring_transaction_processed",
        "recurring_transaction_due",
        "recurring_transaction_failed",
        "recurring_transaction_completed",
    }:
        raise ValueError("Invalid recurring transaction notification type.")

    notification = Notification(
        user_id=recurring_transaction.user_id,
        title="Recurring Transaction",
        message=message,
        notification_type=notification_type,
        is_read=False,
    )

    db.add(notification)
    db.flush()

    return notification


def notify_recurring_transaction_processed(
    db: Session,
    recurring_transaction: RecurringTransaction,
    transaction_id: int,
) -> Notification:
    message = (
        f"Your scheduled {recurring_transaction.transaction_type} "
        f"'{recurring_transaction.title}' for "
        f"{recurring_transaction.currency} "
        f"{Decimal(str(recurring_transaction.amount))} "
        f"was processed successfully. Transaction ID: {transaction_id}."
    )

    return create_recurring_transaction_notification(
        db=db,
        recurring_transaction=recurring_transaction,
        notification_type="recurring_transaction_processed",
        message=message,
    )


def notify_recurring_transaction_due(
    db: Session,
    recurring_transaction: RecurringTransaction,
) -> Notification:
    message = (
        f"Your recurring {recurring_transaction.transaction_type} "
        f"'{recurring_transaction.title}' is due on "
        f"{recurring_transaction.next_due_date.isoformat()}."
    )

    return create_recurring_transaction_notification(
        db=db,
        recurring_transaction=recurring_transaction,
        notification_type="recurring_transaction_due",
        message=message,
    )


def notify_recurring_transaction_failed(
    db: Session,
    recurring_transaction: RecurringTransaction,
    reason: str,
) -> Notification:
    message = (
        f"Your recurring transaction '{recurring_transaction.title}' "
        f"could not be processed. Reason: {reason}"
    )

    return create_recurring_transaction_notification(
        db=db,
        recurring_transaction=recurring_transaction,
        notification_type="recurring_transaction_failed",
        message=message,
    )


def notify_recurring_transaction_completed(
    db: Session,
    recurring_transaction: RecurringTransaction,
) -> Notification:
    message = (
        f"Your recurring transaction '{recurring_transaction.title}' "
        f"has reached its end date and is now completed."
    )

    return create_recurring_transaction_notification(
        db=db,
        recurring_transaction=recurring_transaction,
        notification_type="recurring_transaction_completed",
        message=message,
    )
