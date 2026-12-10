
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.permissions import get_current_active_user
from app.models.user import User

from app.schemas.savings_goal import (
    SavingsGoalCreate,
    SavingsGoalUpdate,
    SavingsGoalResponse,
    SavingsGoalProgressResponse,
    SavingsDeposit,
)

from app.services.savings_service import (
    create_savings_goal,
    get_savings_goal,
    get_savings_goals,
    update_savings_goal,
    deposit_to_savings_goal,
    delete_savings_goal,
    get_savings_goal_progress,
    get_savings_summary,
)

router = APIRouter()


@router.post(
    "/",
    response_model=SavingsGoalResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_new_savings_goal(
    goal_data: SavingsGoalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Create a savings goal."""

    return create_savings_goal(
        db=db,
        user_id=current_user.id,
        goal_data=goal_data,
    )


@router.get(
    "/",
    response_model=list[SavingsGoalResponse],
)
def list_savings_goals(
    active_only: bool = Query(default=False),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """List the authenticated user's savings goals."""

    return get_savings_goals(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        active_only=active_only,
    )


@router.get(
    "/summary",
)
def savings_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Get overall savings summary."""

    return get_savings_summary(
        db=db,
        user_id=current_user.id,
    )


@router.get(
    "/{goal_id}/progress",
    response_model=SavingsGoalProgressResponse,
)
def savings_goal_progress(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Get progress for a specific savings goal."""

    progress = get_savings_goal_progress(
        db=db,
        user_id=current_user.id,
        goal_id=goal_id,
    )

    if progress is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Savings goal not found.",
        )

    return progress


@router.get(
    "/{goal_id}",
    response_model=SavingsGoalResponse,
)
def get_savings_goal_details(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Retrieve one savings goal."""

    goal = get_savings_goal(
        db=db,
        user_id=current_user.id,
        goal_id=goal_id,
    )

    if goal is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Savings goal not found.",
        )

    return goal


@router.post(
    "/{goal_id}/deposit",
    response_model=SavingsGoalResponse,
)
def deposit_savings(
    goal_id: int,
    deposit_data: SavingsDeposit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Deposit money into a savings goal."""

    try:
        goal = deposit_to_savings_goal(
            db=db,
            user_id=current_user.id,
            goal_id=goal_id,
            deposit_data=deposit_data,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    if goal is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Savings goal not found.",
        )

    return goal


@router.put(
    "/{goal_id}",
    response_model=SavingsGoalResponse,
)
def update_existing_savings_goal(
    goal_id: int,
    goal_data: SavingsGoalUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Update a savings goal."""

    try:
        goal = update_savings_goal(
            db=db,
            user_id=current_user.id,
            goal_id=goal_id,
            goal_data=goal_data,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    if goal is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Savings goal not found.",
        )

    return goal


@router.delete(
    "/{goal_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_savings_goal(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Delete a savings goal."""

    deleted = delete_savings_goal(
        db=db,
        user_id=current_user.id,
        goal_id=goal_id,
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Savings goal not found.",
        )

    return None
