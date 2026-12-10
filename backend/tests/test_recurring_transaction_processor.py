
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from app.services.recurring_transaction_processor import (
    process_recurring_transaction,
    process_due_recurring_transactions,
)


def make_recurring_transaction(**overrides):
    values = {
        "id": 1,
        "user_id": 1,
        "title": "Monthly Rent",
        "description": "Monthly house rent",
        "amount": Decimal("5000.00"),
        "transaction_type": "expense",
        "category_id": 1,
        "currency": "ETB",
        "frequency": "monthly",
        "next_due_date": date(2026, 12, 1),
        "start_date": date(2026, 1, 1),
        "end_date": None,
        "is_active": True,
        "last_processed_at": None,
    }

    values.update(overrides)

    return SimpleNamespace(**values)


@patch(
    "app.services.recurring_transaction_processor.create_transaction"
)
def test_process_due_recurring_transaction(mock_create):
    db = MagicMock()
    recurring = make_recurring_transaction()

    mock_create.return_value = SimpleNamespace(id=101)

    result = process_recurring_transaction(
        db=db,
        recurring_transaction=recurring,
        processing_date=date(2026, 12, 1),
    )

    assert result["success"] is True
    assert result["transaction_id"] == 101
    assert recurring.last_processed_at is not None
    assert recurring.next_due_date == date(2027, 1, 1)

    mock_create.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(recurring)


@patch(
    "app.services.recurring_transaction_processor.create_transaction"
)
def test_inactive_recurring_transaction_is_not_processed(mock_create):
    db = MagicMock()
    recurring = make_recurring_transaction(is_active=False)

    result = process_recurring_transaction(
        db=db,
        recurring_transaction=recurring,
        processing_date=date(2026, 12, 1),
    )

    assert result["success"] is False
    assert result["transaction_id"] is None
    mock_create.assert_not_called()


@patch(
    "app.services.recurring_transaction_processor.create_transaction"
)
def test_future_recurring_transaction_is_not_processed(mock_create):
    db = MagicMock()
    recurring = make_recurring_transaction(
        next_due_date=date(2027, 1, 1)
    )

    result = process_recurring_transaction(
        db=db,
        recurring_transaction=recurring,
        processing_date=date(2026, 12, 1),
    )

    assert result["success"] is False
    assert result["transaction_id"] is None
    mock_create.assert_not_called()


@patch(
    "app.services.recurring_transaction_processor.create_transaction"
)
def test_failed_transaction_creation_rolls_back(mock_create):
    db = MagicMock()
    recurring = make_recurring_transaction()

    mock_create.side_effect = RuntimeError("Database failure")

    with pytest.raises(RuntimeError):
        process_recurring_transaction(
            db=db,
            recurring_transaction=recurring,
            processing_date=date(2026, 12, 1),
        )

    db.rollback.assert_called_once()


@patch(
    "app.services.recurring_transaction_processor.get_due_recurring_transactions"
)
@patch(
    "app.services.recurring_transaction_processor.process_recurring_transaction"
)
def test_process_all_due_recurring_transactions(
    mock_process,
    mock_get_due,
):
    db = MagicMock()

    first = make_recurring_transaction(id=1)
    second = make_recurring_transaction(id=2)

    mock_get_due.return_value = [first, second]

    mock_process.side_effect = [
        {
            "success": True,
            "message": "Processed",
            "transaction_id": 101,
        },
        {
            "success": True,
            "message": "Processed",
            "transaction_id": 102,
        },
    ]

    result = process_due_recurring_transactions(
        db=db,
        processing_date=date(2026, 12, 1),
    )

    assert result["total_due"] == 2
    assert result["successful"] == 2
    assert result["failed"] == 0
    assert len(result["results"]) == 2


@patch(
    "app.services.recurring_transaction_processor.create_transaction"
)
def test_last_due_transaction_deactivates_schedule(mock_create):
    db = MagicMock()

    recurring = make_recurring_transaction(
        next_due_date=date(2026, 12, 1),
        end_date=date(2026, 12, 1),
    )

    mock_create.return_value = SimpleNamespace(id=103)

    result = process_recurring_transaction(
        db=db,
        recurring_transaction=recurring,
        processing_date=date(2026, 12, 1),
    )

    assert result["success"] is True
    assert recurring.is_active is False
    assert recurring.last_processed_at is not None
