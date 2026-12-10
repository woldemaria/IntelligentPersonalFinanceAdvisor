
from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.budget import Budget
from app.models.category import Category
from app.schemas.budget import BudgetCreate, BudgetUpdate


def validate_budget_category(
    db: Session,
    category_id: int | None,
) -> None:
    """Validate that a budget category exists and is active."""

    if category_id is None:
        return

    category = (
        db.query(Category)
        .filter(
            Category.id == category_id,
            Category.is_active.is_(True),
        )
        .first()
    )

    if category is None:
        raise ValueError("The selected category does not exist or is inactive.")

    if category.category_type != "expense":
        raise ValueError("A budget can only use an expense category.")


def create_budget(
    db: Session,
    user_id: int,
    budget_data: BudgetCreate,
) -> Budget:
    """Create a budget for a user."""

    data = budget_data.model_dump()

    validate_budget_category(
        db,
        data.get("category_id"),
    )

    budget = Budget(
        user_id=user_id,
        spent_amount=Decimal("0.00"),
        **data,
    )

    try:
        db.add(budget)
        db.commit()
        db.refresh(budget)
        return budget

    except Exception:
        db.rollback()
        raise


def get_budget(
    db: Session,
    user_id: int,
    budget_id: int,
) -> Budget | None:
    """Get one budget belonging to a user."""

    return (
        db.query(Budget)
        .filter(
            Budget.id == budget_id,
            Budget.user_id == user_id,
        )
        .first()
    )


def get_budgets(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    active_only: bool = False,
) -> list[Budget]:
    """Get all budgets belonging to a user."""

    query = db.query(Budget).filter(
        Budget.user_id == user_id
    )

    if active_only:
        query = query.filter(Budget.is_active.is_(True))

    return (
        query.order_by(Budget.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_budget(
    db: Session,
    user_id: int,
    budget_id: int,
    budget_data: BudgetUpdate,
) -> Budget | None:
    """Update a user's budget."""

    budget = get_budget(db, user_id, budget_id)

    if budget is None:
        return None

    update_data = budget_data.model_dump(exclude_unset=True)

    new_category_id = update_data.get(
        "category_id",
        budget.category_id,
    )

    validate_budget_category(
        db,
        new_category_id,
    )

    # Prevent a new budget amount from becoming lower than
    # the amount already spent.
    new_amount = update_data.get("amount", budget.amount)

    if new_amount is not None and new_amount < budget.spent_amount:
        raise ValueError(
            "The budget amount cannot be lower than the amount already spent."
        )

    for field, value in update_data.items():
        setattr(budget, field, value)

    try:
        db.commit()
        db.refresh(budget)
        return budget

    except Exception:
        db.rollback()
        raise


def delete_budget(
    db: Session,
    user_id: int,
    budget_id: int,
) -> bool:
    """Delete a budget belonging to a user."""

    budget = get_budget(db, user_id, budget_id)

    if budget is None:
        return False

    try:
        db.delete(budget)
        db.commit()
        return True

    except Exception:
        db.rollback()
        raise


def update_budget_spending(
    db: Session,
    user_id: int,
    budget_id: int,
    amount: Decimal,
) -> Budget | None:
    """Add an expense amount to a budget's spending total."""

    if amount <= 0:
        raise ValueError("The spending amount must be greater than zero.")

    budget = get_budget(db, user_id, budget_id)

    if budget is None:
        return None

    if not budget.is_active:
        raise ValueError("Cannot update an inactive budget.")

    budget.spent_amount += amount

    try:
        db.commit()
        db.refresh(budget)
        return budget

    except Exception:
        db.rollback()
        raise


def get_budget_progress(
    db: Session,
    user_id: int,
    budget_id: int,
) -> dict | None:
    """Calculate budget progress."""

    budget = get_budget(db, user_id, budget_id)

    if budget is None:
        return None

    return {
        "budget_id": budget.id,
        "budget_name": budget.name,
        "budget_amount": budget.amount,
        "spent_amount": budget.spent_amount,
        "remaining_amount": budget.remaining_amount,
        "percentage_used": budget.percentage_used,
        "is_exceeded": budget.is_exceeded,
        "is_active": budget.is_active,
        "currency": budget.currency,
    }


def get_total_budget_summary(
    db: Session,
    user_id: int,
) -> dict:
    """Calculate the overall budget summary for a user."""

    budgets = (
        db.query(Budget)
        .filter(
            Budget.user_id == user_id,
            Budget.is_active.is_(True),
        )
        .all()
    )

    total_budget = sum(
        (budget.amount for budget in budgets),
        Decimal("0.00"),
    )

    total_spent = sum(
        (budget.spent_amount for budget in budgets),
        Decimal("0.00"),
    )

    total_remaining = total_budget - total_spent

    exceeded_count = sum(
        1 for budget in budgets if budget.is_exceeded
    )

    return {
        "total_budgets": len(budgets),
        "total_budget": total_budget,
        "total_spent": total_spent,
        "total_remaining": total_remaining,
        "exceeded_budgets": exceeded_count,
        "currency": budgets[0].currency if budgets else "ETB",
    }
