
from datetime import date, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.permissions import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.models.recurring_transaction import RecurringTransaction

router = APIRouter()


@router.get("/")
def get_upcoming_recurring_transactions(
    days: int = Query(default=30, ge=1, le=365),
    transaction_type: str | None = Query(
        default=None,
        pattern="^(income|expense)$",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    today = date.today()
    end_date = today + timedelta(days=days)

    query = db.query(RecurringTransaction).filter(
        RecurringTransaction.user_id == current_user.id,
        RecurringTransaction.is_active.is_(True),
        RecurringTransaction.next_due_date >= today,
        RecurringTransaction.next_due_date <= end_date,
    )

    if transaction_type:
        query = query.filter(
            RecurringTransaction.transaction_type == transaction_type
        )

    schedules = query.order_by(
        RecurringTransaction.next_due_date.asc()
    ).all()

    results = [
        {
            "id": schedule.id,
            "title": schedule.title,
            "description": schedule.description,
            "amount": schedule.amount,
            "currency": schedule.currency,
            "transaction_type": schedule.transaction_type,
            "frequency": schedule.frequency,
            "next_due_date": schedule.next_due_date,
            "days_until_due": (
                schedule.next_due_date - today
            ).days,
            "category_id": schedule.category_id,
        }
        for schedule in schedules
    ]

    return {
        "period_start": today,
        "period_end": end_date,
        "days": days,
        "total": len(results),
        "upcoming_transactions": results,
    }
