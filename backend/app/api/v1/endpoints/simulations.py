from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.permissions import get_current_active_user
from app.models.user import User
from app.services.simulation_service import (
    simulate_savings_projection,
    simulate_debt_repayment,
    simulate_budget_scenario,
)


router = APIRouter()


@router.get("/savings-projection")
def savings_projection(
    monthly_saving: Decimal = Query(gt=0),
    months: int = Query(gt=0, le=120),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Project savings growth over time."""
    return simulate_savings_projection(
        db=db,
        user_id=current_user.id,
        monthly_saving=monthly_saving,
        months=months,
    )


@router.post("/debt-repayment")
def debt_repayment(
    principal: Decimal,
    monthly_payment: Decimal,
    annual_interest_rate: Decimal,
    current_user: User = Depends(get_current_active_user),
):
    """Simulate a debt repayment schedule."""
    return simulate_debt_repayment(
        principal=principal,
        monthly_payment=monthly_payment,
        annual_interest_rate=annual_interest_rate,
    )


@router.get("/budget-scenario")
def budget_scenario(
    expense_reduction_percent: Decimal = Query(ge=0, le=100),
    months: int = Query(default=1, gt=0, le=120),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Estimate savings from reducing expenses."""
    return simulate_budget_scenario(
        db=db,
        user_id=current_user.id,
        expense_reduction_percent=expense_reduction_percent,
        months=months,
    )
