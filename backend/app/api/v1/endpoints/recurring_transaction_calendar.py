
from datetime import date, timedelta
from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.permissions import get_current_user
from app.database.session import get_db
from app.models.recurring_transaction import RecurringTransaction
from app.services.recurring_transaction_service import (
    calculate_next_due_date,
)

router = APIRouter()


@router.get(
    "/",
    summary="Get recurring transactions calendar",
    description=(
        "Returns projected recurring income and expense occurrences "
        "within a selected date range."
    ),
)
def get_recurring_transaction_calendar(
    start_date: date = Query(...),
    end_date: date = Query(...),
    transaction_type: Optional[str] = Query(
        default=None,
        pattern="^(income|expense)$",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if end_date < start_date:
        raise HTTPException(
            status_code=400,
            detail="end_date must be greater than or equal to start_date.",
        )

    if (end_date - start_date).days > 366:
        raise HTTPException(
            status_code=400,
            detail="Calendar date range cannot exceed 366 days.",
        )

    query = db.query(RecurringTransaction).filter(
        RecurringTransaction.user_id == current_user.id,
        RecurringTransaction.is_active.is_(True),
        RecurringTransaction.next_due_date <= end_date,
    )

    if transaction_type:
        query = query.filter(
            RecurringTransaction.transaction_type == transaction_type
        )

    schedules = query.order_by(
        RecurringTransaction.next_due_date.asc()
    ).all()

    events = []

    for schedule in schedules:
        occurrence_date = schedule.next_due_date

        while occurrence_date <= end_date:
            if schedule.end_date and occurrence_date > schedule.end_date:
                break

            if occurrence_date >= start_date:
                events.append(
                    {
                        "recurring_transaction_id": schedule.id,
                        "title": schedule.title,
                        "occurrence_date": occurrence_date.isoformat(),
                        "amount": str(Decimal(schedule.amount)),
                        "currency": schedule.currency,
                        "transaction_type": schedule.transaction_type,
                        "frequency": schedule.frequency,
                        "category_id": schedule.category_id,
                    }
                )

            next_date = calculate_next_due_date(
                occurrence_date,
                schedule.frequency,
            )

            if next_date <= occurrence_date:
                raise HTTPException(
                    status_code=500,
                    detail=(
                        "Invalid recurring schedule frequency calculation."
                    ),
                )

            occurrence_date = next_date

    events.sort(
        key=lambda event: (
            event["occurrence_date"],
            event["transaction_type"],
            event["title"],
        )
    )

    total_income = sum(
        (
            Decimal(event["amount"])
            for event in events
            if event["transaction_type"] == "income"
        ),
        Decimal("0.00"),
    )

    total_expenses = sum(
        (
            Decimal(event["amount"])
            for event in events
            if event["transaction_type"] == "expense"
        ),
        Decimal("0.00"),
    )

    return {
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "total_events": len(events),
        "total_income": str(total_income),
        "total_expenses": str(total_expenses),
        "net_recurring_amount": str(total_income - total_expenses),
        "events": events,
    }
