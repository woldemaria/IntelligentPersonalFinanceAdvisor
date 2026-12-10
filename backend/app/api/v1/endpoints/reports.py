from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.permissions import get_current_active_user
from app.models.user import User
from app.services.report_service import (
    get_financial_summary,
    get_budget_report,
    get_savings_report,
    get_debt_report,
)


router = APIRouter()


@router.get("/summary")
def financial_summary(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Return an income/expense summary for the authenticated user."""
    return get_financial_summary(
        db=db,
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date,
    )


@router.get("/budgets")
def budget_report(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Return budget utilization for the authenticated user."""
    return get_budget_report(db=db, user_id=current_user.id)


@router.get("/savings")
def savings_report(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Return savings goal progress for the authenticated user."""
    return get_savings_report(db=db, user_id=current_user.id)


@router.get("/debts")
def debt_report(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Return outstanding debt for the authenticated user."""
    return get_debt_report(db=db, user_id=current_user.id)
