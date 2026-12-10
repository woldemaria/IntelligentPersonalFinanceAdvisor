
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.permissions import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.services.recurring_financial_report_service import (
    get_recurring_financial_report,
    get_recurring_financial_report_by_type,
)

router = APIRouter()


@router.get(
    "/summary",
    status_code=status.HTTP_200_OK,
)
def get_recurring_report_summary(
    currency: str = Query(
        default="ETB",
        min_length=3,
        max_length=3,
        pattern=r"^[A-Za-z]{3}$",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_recurring_financial_report(
        db=db,
        user_id=current_user.id,
        currency=currency.upper(),
    )


@router.get(
    "/by-type",
    status_code=status.HTTP_200_OK,
)
def get_recurring_report_by_type(
    transaction_type: Literal["income", "expense"] = Query(...),
    currency: str = Query(
        default="ETB",
        min_length=3,
        max_length=3,
        pattern=r"^[A-Za-z]{3}$",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return get_recurring_financial_report_by_type(
            db=db,
            user_id=current_user.id,
            transaction_type=transaction_type,
            currency=currency.upper(),
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
