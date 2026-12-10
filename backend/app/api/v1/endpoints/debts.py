
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.permissions import get_current_active_user
from app.models.user import User

from app.schemas.debt import (
    DebtCreate,
    DebtUpdate,
    DebtRepayment,
    DebtResponse,
)

from app.services.debt_service import (
    create_debt,
    get_debt,
    get_debts,
    update_debt,
    repay_debt,
    delete_debt,
    get_debt_progress,
    get_debt_summary,
)

router = APIRouter()


@router.post(
    "/",
    response_model=DebtResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_new_debt(
    debt_data: DebtCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Create a debt record."""

    try:
        return create_debt(
            db=db,
            user_id=current_user.id,
            debt_data=debt_data,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.get(
    "/",
    response_model=list[DebtResponse],
)
def list_debts(
    active_only: bool = Query(default=False),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """List the authenticated user's debts."""

    return get_debts(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        active_only=active_only,
    )


@router.get("/summary")
def debt_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Get an overall debt summary."""

    return get_debt_summary(
        db=db,
        user_id=current_user.id,
    )


@router.get("/{debt_id}/progress")
def debt_progress(
    debt_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Get repayment progress for one debt."""

    progress = get_debt_progress(
        db=db,
        user_id=current_user.id,
        debt_id=debt_id,
    )

    if progress is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Debt not found.",
        )

    return progress


@router.get(
    "/{debt_id}",
    response_model=DebtResponse,
)
def get_debt_details(
    debt_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Retrieve one debt belonging to the authenticated user."""

    debt = get_debt(
        db=db,
        user_id=current_user.id,
        debt_id=debt_id,
    )

    if debt is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Debt not found.",
        )

    return debt


@router.post(
    "/{debt_id}/repay",
    response_model=DebtResponse,
)
def make_debt_repayment(
    debt_id: int,
    repayment_data: DebtRepayment,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Record a debt repayment."""

    try:
        debt = repay_debt(
            db=db,
            user_id=current_user.id,
            debt_id=debt_id,
            repayment_data=repayment_data,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    if debt is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Debt not found.",
        )

    return debt


@router.put(
    "/{debt_id}",
    response_model=DebtResponse,
)
def update_existing_debt(
    debt_id: int,
    debt_data: DebtUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Update a debt record."""

    try:
        debt = update_debt(
            db=db,
            user_id=current_user.id,
            debt_id=debt_id,
            debt_data=debt_data,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    if debt is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Debt not found.",
        )

    return debt


@router.delete(
    "/{debt_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_debt(
    debt_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Delete a debt record."""

    deleted = delete_debt(
        db=db,
        user_id=current_user.id,
        debt_id=debt_id,
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Debt not found.",
        )

    return None
