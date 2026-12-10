
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.permissions import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.recurring_transaction import (
    RecurringTransactionCreate,
    RecurringTransactionUpdate,
    RecurringTransactionResponse,
    RecurringTransactionSummary,
)
from app.services.recurring_transaction_service import (
    create_recurring_transaction,
    get_recurring_transaction,
    get_recurring_transactions,
    update_recurring_transaction,
    delete_recurring_transaction,
    get_recurring_transaction_summary,
)

router = APIRouter()


@router.post(
    "/",
    response_model=RecurringTransactionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_recurring_transaction_endpoint(
    transaction_data: RecurringTransactionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return create_recurring_transaction(
            db=db,
            user_id=current_user.id,
            transaction_data=transaction_data,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.get(
    "/",
    response_model=list[RecurringTransactionResponse],
)
def list_recurring_transactions(
    is_active: Optional[bool] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_recurring_transactions(
        db=db,
        user_id=current_user.id,
        is_active=is_active,
        skip=skip,
        limit=limit,
    )


@router.get(
    "/summary",
    response_model=RecurringTransactionSummary,
)
def recurring_transactions_summary(
    currency: str = Query(default="ETB", min_length=3, max_length=3),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_recurring_transaction_summary(
        db=db,
        user_id=current_user.id,
        currency=currency.upper(),
    )


@router.get(
    "/{recurring_transaction_id}",
    response_model=RecurringTransactionResponse,
)
def retrieve_recurring_transaction(
    recurring_transaction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    transaction = get_recurring_transaction(
        db=db,
        user_id=current_user.id,
        recurring_transaction_id=recurring_transaction_id,
    )

    if transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recurring transaction not found.",
        )

    return transaction


@router.put(
    "/{recurring_transaction_id}",
    response_model=RecurringTransactionResponse,
)
def edit_recurring_transaction(
    recurring_transaction_id: int,
    transaction_data: RecurringTransactionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        transaction = update_recurring_transaction(
            db=db,
            user_id=current_user.id,
            recurring_transaction_id=recurring_transaction_id,
            transaction_data=transaction_data,
        )

        if transaction is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recurring transaction not found.",
            )

        return transaction

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.patch(
    "/{recurring_transaction_id}/activate",
    response_model=RecurringTransactionResponse,
)
def activate_recurring_transaction(
    recurring_transaction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    transaction_data = RecurringTransactionUpdate(is_active=True)

    transaction = update_recurring_transaction(
        db=db,
        user_id=current_user.id,
        recurring_transaction_id=recurring_transaction_id,
        transaction_data=transaction_data,
    )

    if transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recurring transaction not found.",
        )

    return transaction


@router.patch(
    "/{recurring_transaction_id}/deactivate",
    response_model=RecurringTransactionResponse,
)
def deactivate_recurring_transaction(
    recurring_transaction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    transaction_data = RecurringTransactionUpdate(is_active=False)

    transaction = update_recurring_transaction(
        db=db,
        user_id=current_user.id,
        recurring_transaction_id=recurring_transaction_id,
        transaction_data=transaction_data,
    )

    if transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recurring transaction not found.",
        )

    return transaction


@router.delete(
    "/{recurring_transaction_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_recurring_transaction(
    recurring_transaction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    deleted = delete_recurring_transaction(
        db=db,
        user_id=current_user.id,
        recurring_transaction_id=recurring_transaction_id,
    )

    if deleted is False or deleted is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recurring transaction not found.",
        )

    return None
