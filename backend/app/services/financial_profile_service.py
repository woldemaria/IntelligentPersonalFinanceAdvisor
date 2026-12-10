
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy.orm import Session

from app.models.financial_profile import FinancialProfile
from app.schemas.financial_profile import (
    FinancialProfileCreate,
    FinancialProfileUpdate,
)


def create_financial_profile(
    db: Session,
    user_id: int,
    profile_data: FinancialProfileCreate,
) -> FinancialProfile:
    """Create a financial profile for a user."""

    existing_profile = get_financial_profile(db, user_id)

    if existing_profile is not None:
        raise ValueError(
            "A financial profile already exists for this user."
        )

    profile = FinancialProfile(
        user_id=user_id,
        **profile_data.model_dump(),
    )

    try:
        db.add(profile)
        db.commit()
        db.refresh(profile)
        return profile
    except Exception:
        db.rollback()
        raise


def get_financial_profile(
    db: Session,
    user_id: int,
) -> FinancialProfile | None:
    """Retrieve the authenticated user's financial profile."""

    return (
        db.query(FinancialProfile)
        .filter(FinancialProfile.user_id == user_id)
        .first()
    )


def update_financial_profile(
    db: Session,
    user_id: int,
    profile_data: FinancialProfileUpdate,
) -> FinancialProfile | None:
    """Update a user's financial profile."""

    profile = get_financial_profile(db, user_id)

    if profile is None:
        return None

    update_data = profile_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(profile, field, value)

    try:
        db.commit()
        db.refresh(profile)
        return profile
    except Exception:
        db.rollback()
        raise


def delete_financial_profile(
    db: Session,
    user_id: int,
) -> bool:
    """Delete a user's financial profile."""

    profile = get_financial_profile(db, user_id)

    if profile is None:
        return False

    try:
        db.delete(profile)
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise


def calculate_financial_metrics(
    profile: FinancialProfile,
) -> dict:
    """Calculate important financial indicators."""

    monthly_income = profile.monthly_income or Decimal("0.00")
    monthly_expenses = profile.monthly_expenses or Decimal("0.00")
    total_savings = profile.total_savings or Decimal("0.00")

    monthly_balance = monthly_income - monthly_expenses

    if monthly_income > 0:
        savings_rate = (
            monthly_balance / monthly_income
        ) * Decimal("100")
    else:
        savings_rate = Decimal("0.00")

    savings_rate = savings_rate.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )

    return {
        "monthly_income": monthly_income,
        "monthly_expenses": monthly_expenses,
        "monthly_balance": monthly_balance,
        "total_savings": total_savings,
        "savings_rate": savings_rate,
        "risk_tolerance": profile.risk_tolerance,
        "financial_goals": profile.financial_goals,
        "employment_status": profile.employment_status,
        "currency": profile.currency,
    }


def get_financial_health_snapshot(
    db: Session,
    user_id: int,
) -> dict | None:
    """Generate a preliminary financial health snapshot."""

    profile = get_financial_profile(db, user_id)

    if profile is None:
        return None

    metrics = calculate_financial_metrics(profile)

    savings_rate = metrics["savings_rate"]
    monthly_balance = metrics["monthly_balance"]

    if monthly_balance < 0:
        financial_status = "deficit"
    elif savings_rate >= 20:
        financial_status = "healthy"
    elif savings_rate >= 10:
        financial_status = "moderate"
    else:
        financial_status = "needs_improvement"

    metrics["financial_status"] = financial_status

    return metrics
