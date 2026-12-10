
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.permissions import get_current_active_user
from app.models.user import User
from app.schemas.budget import (
    BudgetCreate,
    BudgetUpdate,
    BudgetResponse,
    BudgetProgressResponse,
)
from app.services.budget_service import (
    create_budget,
    get_budget,
    get_budgets,
    update_budget,
    delete_budget,
    get_budget_progress,
    get_total_budget_summary,
)

router = APIRouter()


@router.post(
    "/",
    response_model=BudgetResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_new_budget(
    budget_data: BudgetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Create a budget for the authenticated user."""

    try:
        return create_budget(
            db=db,
            user_id=current_user.id,
            budget_data=budget_data,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.get(
    "/",
    response_model=list[BudgetResponse],
)
def list_budgets(
    active_only: bool = Query(default=False),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """List budgets belonging to the authenticated user."""

    return get_budgets(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        active_only=active_only,
    )


@router.get(
    "/summary",
)
def budget_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Get the overall budget summary."""

    return get_total_budget_summary(
        db=db,
        user_id=current_user.id,
    )


@router.get(
    "/{budget_id}/progress",
    response_model=BudgetProgressResponse,
)
def budget_progress(
    budget_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Get progress for one budget."""

    progress = get_budget_progress(
        db=db,
        user_id=current_user.id,
        budget_id=budget_id,
    )

    if progress is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found.",
        )

    return progress


@router.get(
    "/{budget_id}",
    response_model=BudgetResponse,
)
def get_budget_details(
    budget_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Get one budget belonging to the authenticated user."""

    budget = get_budget(
        db=db,
        user_id=current_user.id,
        budget_id=budget_id,
    )

    if budget is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found.",
        )

    return budget


@router.put(
    "/{budget_id}",
    response_model=BudgetResponse,
)
def update_existing_budget(
    budget_id: int,
    budget_data: BudgetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Update a budget belonging to the authenticated user."""

    try:
        budget = update_budget(
            db=db,
            user_id=current_user.id,
            budget_id=budget_id,
            budget_data=budget_data,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    if budget is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found.",
        )

    return budget


@router.delete(
    "/{budget_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Delete a budget belonging to the authenticated user."""

    deleted = delete_budget(
        db=db,
        user_id=current_user.id,
        budget_id=budget_id,
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found.",
        )

    return None
