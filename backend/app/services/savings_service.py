
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.savings_goal import SavingsGoal
from app.schemas.savings_goal import (
    SavingsGoalCreate,
    SavingsGoalUpdate,
    SavingsDeposit,
)


def create_savings_goal(
    db: Session,
    user_id: int,
    goal_data: SavingsGoalCreate,
) -> SavingsGoal:
    """Create a savings goal for a user."""

    goal = SavingsGoal(
        user_id=user_id,
        saved_amount=Decimal("0.00"),
        status="active",
        **goal_data.model_dump(),
    )

    try:
        db.add(goal)
        db.commit()
        db.refresh(goal)
        return goal
    except Exception:
        db.rollback()
        raise


def get_savings_goal(
    db: Session,
    user_id: int,
    goal_id: int,
) -> SavingsGoal | None:
    """Retrieve one savings goal belonging to a user."""

    return (
        db.query(SavingsGoal)
        .filter(
            SavingsGoal.id == goal_id,
            SavingsGoal.user_id == user_id,
        )
        .first()
    )


def get_savings_goals(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    active_only: bool = False,
) -> list[SavingsGoal]:
    """Retrieve savings goals belonging to a user."""

    query = db.query(SavingsGoal).filter(
        SavingsGoal.user_id == user_id
    )

    if active_only:
        query = query.filter(
            SavingsGoal.status == "active"
        )

    return (
        query.order_by(SavingsGoal.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_savings_goal(
    db: Session,
    user_id: int,
    goal_id: int,
    goal_data: SavingsGoalUpdate,
) -> SavingsGoal | None:
    """Update a savings goal."""

    goal = get_savings_goal(db, user_id, goal_id)

    if goal is None:
        return None

    update_data = goal_data.model_dump(exclude_unset=True)

    new_target = update_data.get(
        "target_amount",
        goal.target_amount,
    )

    if new_target is not None and new_target < goal.saved_amount:
        raise ValueError(
            "The target amount cannot be lower than the amount already saved."
        )

    if goal.status == "completed":
        raise ValueError(
            "A completed savings goal cannot be updated."
        )

    for field, value in update_data.items():
        setattr(goal, field, value)

    if goal.saved_amount >= goal.target_amount:
        goal.status = "completed"

    try:
        db.commit()
        db.refresh(goal)
        return goal
    except Exception:
        db.rollback()
        raise


def deposit_to_savings_goal(
    db: Session,
    user_id: int,
    goal_id: int,
    deposit_data: SavingsDeposit,
) -> SavingsGoal | None:
    """Add money to a savings goal."""

    goal = get_savings_goal(db, user_id, goal_id)

    if goal is None:
        return None

    if goal.status != "active":
        raise ValueError(
            "Deposits are only allowed for active savings goals."
        )

    deposit_amount = deposit_data.amount

    if deposit_amount <= 0:
        raise ValueError(
            "Deposit amount must be greater than zero."
        )

    new_saved_amount = goal.saved_amount + deposit_amount

    goal.saved_amount = new_saved_amount

    if goal.saved_amount >= goal.target_amount:
        goal.status = "completed"

    try:
        db.commit()
        db.refresh(goal)
        return goal
    except Exception:
        db.rollback()
        raise


def delete_savings_goal(
    db: Session,
    user_id: int,
    goal_id: int,
) -> bool:
    """Delete a savings goal belonging to a user."""

    goal = get_savings_goal(db, user_id, goal_id)

    if goal is None:
        return False

    try:
        db.delete(goal)
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise


def get_savings_goal_progress(
    db: Session,
    user_id: int,
    goal_id: int,
) -> dict | None:
    """Calculate savings goal progress."""

    goal = get_savings_goal(db, user_id, goal_id)

    if goal is None:
        return None

    return {
        "goal_id": goal.id,
        "goal_name": goal.name,
        "target_amount": goal.target_amount,
        "saved_amount": goal.saved_amount,
        "remaining_amount": goal.remaining_amount,
        "progress_percentage": goal.progress_percentage,
        "status": goal.status,
        "is_completed": goal.is_completed,
        "target_date": goal.target_date,
        "currency": goal.currency,
    }


def get_savings_summary(
    db: Session,
    user_id: int,
) -> dict:
    """Calculate the user's overall savings summary."""

    goals = (
        db.query(SavingsGoal)
        .filter(SavingsGoal.user_id == user_id)
        .all()
    )

    total_target = sum(
        (goal.target_amount for goal in goals),
        Decimal("0.00"),
    )

    total_saved = sum(
        (goal.saved_amount for goal in goals),
        Decimal("0.00"),
    )

    active_goals = sum(
        1 for goal in goals if goal.status == "active"
    )

    completed_goals = sum(
        1 for goal in goals if goal.status == "completed"
    )

    return {
        "total_goals": len(goals),
        "active_goals": active_goals,
        "completed_goals": completed_goals,
        "total_target": total_target,
        "total_saved": total_saved,
        "total_remaining": max(
            total_target - total_saved,
            Decimal("0.00"),
        ),
        "currency": goals[0].currency if goals else "ETB",
    }
