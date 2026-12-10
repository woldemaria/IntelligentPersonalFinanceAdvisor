
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate


DEFAULT_CATEGORIES = [
    {
        "name": "Salary",
        "category_type": "income",
        "description": "Monthly salary and employment income.",
        "icon": "wallet",
        "color": "#16A34A",
    },
    {
        "name": "Business",
        "category_type": "income",
        "description": "Income generated from business activities.",
        "icon": "briefcase",
        "color": "#059669",
    },
    {
        "name": "Investment",
        "category_type": "income",
        "description": "Returns from investments.",
        "icon": "trending-up",
        "color": "#0D9488",
    },
    {
        "name": "Freelance",
        "category_type": "income",
        "description": "Freelance and contract income.",
        "icon": "laptop",
        "color": "#0891B2",
    },
    {
        "name": "Other Income",
        "category_type": "income",
        "description": "Other sources of income.",
        "icon": "plus-circle",
        "color": "#22C55E",
    },
    {
        "name": "Food",
        "category_type": "expense",
        "description": "Groceries, meals, and food purchases.",
        "icon": "utensils",
        "color": "#F97316",
    },
    {
        "name": "Housing",
        "category_type": "expense",
        "description": "Rent, utilities, and housing costs.",
        "icon": "house",
        "color": "#DC2626",
    },
    {
        "name": "Transportation",
        "category_type": "expense",
        "description": "Transport, fuel, and vehicle expenses.",
        "icon": "car",
        "color": "#2563EB",
    },
    {
        "name": "Healthcare",
        "category_type": "expense",
        "description": "Medical and healthcare expenses.",
        "icon": "heart-pulse",
        "color": "#E11D48",
    },
    {
        "name": "Education",
        "category_type": "expense",
        "description": "Education, courses, and learning expenses.",
        "icon": "graduation-cap",
        "color": "#7C3AED",
    },
    {
        "name": "Shopping",
        "category_type": "expense",
        "description": "Clothing and personal shopping.",
        "icon": "shopping-bag",
        "color": "#9333EA",
    },
    {
        "name": "Entertainment",
        "category_type": "expense",
        "description": "Recreation and entertainment.",
        "icon": "film",
        "color": "#DB2777",
    },
    {
        "name": "Communication",
        "category_type": "expense",
        "description": "Phone, internet, and communication costs.",
        "icon": "smartphone",
        "color": "#0891B2",
    },
    {
        "name": "Debt Payment",
        "category_type": "expense",
        "description": "Loan and debt repayment expenses.",
        "icon": "credit-card",
        "color": "#B45309",
    },
    {
        "name": "Other Expense",
        "category_type": "expense",
        "description": "Other miscellaneous expenses.",
        "icon": "circle-dollar-sign",
        "color": "#64748B",
    },
]


def create_category(
    db: Session,
    category_data: CategoryCreate,
) -> Category:
    """Create a custom financial category."""

    category = Category(
        **category_data.model_dump(),
        is_default=False,
    )

    try:
        db.add(category)
        db.commit()
        db.refresh(category)
        return category

    except IntegrityError as exc:
        db.rollback()
        raise ValueError(
            "A category with this name and type already exists."
        ) from exc

    except Exception:
        db.rollback()
        raise


def get_category_by_id(
    db: Session,
    category_id: int,
) -> Category | None:
    """Retrieve a category by its ID."""

    return (
        db.query(Category)
        .filter(Category.id == category_id)
        .first()
    )


def get_categories(
    db: Session,
    category_type: str | None = None,
    active_only: bool = True,
    include_defaults: bool = True,
    skip: int = 0,
    limit: int = 100,
) -> list[Category]:
    """Retrieve categories with optional filtering."""

    query = db.query(Category)

    if category_type:
        query = query.filter(
            Category.category_type == category_type
        )

    if active_only:
        query = query.filter(Category.is_active.is_(True))

    if not include_defaults:
        query = query.filter(Category.is_default.is_(False))

    return (
        query.order_by(
            Category.category_type.asc(),
            Category.name.asc(),
        )
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_category(
    db: Session,
    category_id: int,
    category_data: CategoryUpdate,
) -> Category | None:
    """Update an existing category."""

    category = get_category_by_id(db, category_id)

    if category is None:
        return None

    if category.is_default:
        raise ValueError(
            "Default categories cannot be modified."
        )

    update_data = category_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        if value is not None:
            setattr(category, field, value)

    try:
        db.commit()
        db.refresh(category)
        return category

    except IntegrityError as exc:
        db.rollback()
        raise ValueError(
            "A category with this name and type already exists."
        ) from exc

    except Exception:
        db.rollback()
        raise


def deactivate_category(
    db: Session,
    category_id: int,
) -> Category | None:
    """Deactivate a category without deleting transaction history."""

    category = get_category_by_id(db, category_id)

    if category is None:
        return None

    if category.is_default:
        raise ValueError(
            "Default categories cannot be deactivated."
        )

    category.is_active = False

    try:
        db.commit()
        db.refresh(category)
        return category

    except Exception:
        db.rollback()
        raise


def activate_category(
    db: Session,
    category_id: int,
) -> Category | None:
    """Reactivate a custom category."""

    category = get_category_by_id(db, category_id)

    if category is None:
        return None

    category.is_active = True

    try:
        db.commit()
        db.refresh(category)
        return category

    except Exception:
        db.rollback()
        raise


def delete_category(
    db: Session,
    category_id: int,
) -> bool:
    """Delete a custom category."""

    category = get_category_by_id(db, category_id)

    if category is None:
        return False

    if category.is_default:
        raise ValueError(
            "Default categories cannot be deleted."
        )

    try:
        db.delete(category)
        db.commit()
        return True

    except Exception:
        db.rollback()
        raise


def initialize_default_categories(
    db: Session,
) -> int:
    """Create missing default categories without duplicating existing ones."""

    created_count = 0

    try:
        for category_data in DEFAULT_CATEGORIES:
            existing = (
                db.query(Category)
                .filter(
                    Category.name == category_data["name"],
                    Category.category_type == category_data["category_type"],
                )
                .first()
            )

            if existing is not None:
                continue

            category = Category(
                **category_data,
                is_default=True,
                is_active=True,
            )

            db.add(category)
            created_count += 1

        db.commit()
        return created_count

    except Exception:
        db.rollback()
        raise


def count_categories(
    db: Session,
    category_type: str | None = None,
) -> int:
    """Count all active categories, optionally by type."""

    query = db.query(Category).filter(
        Category.is_active.is_(True)
    )

    if category_type:
        query = query.filter(
            Category.category_type == category_type
        )

    return query.count()
