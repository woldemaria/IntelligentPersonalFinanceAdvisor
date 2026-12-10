from decimal import Decimal

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.permissions import get_current_active_user
from app.database.session import get_db
from app.models.user import User
from app.ai.financial_health.health_score import calculate_health_score
from app.services.report_service import get_financial_summary
from app.services.savings_service import get_savings_summary
from app.services.debt_service import get_debt_summary
from app.services.financial_recommendation_service import (
    get_financial_recommendations,
)


router = APIRouter()


@router.get("/score")
def health_score(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    Return the authenticated user's financial health score,
    financial recommendations, risk assessment, and metrics.
    """

    # Existing score calculation (to be corrected in the next step).
    summary = get_financial_summary(
        db=db,
        user_id=current_user.id,
    )

    savings_summary = get_savings_summary(
        db=db,
        user_id=current_user.id,
    )

    debt_summary = get_debt_summary(
        db=db,
        user_id=current_user.id,
    )

    total_savings = savings_summary.get(
        "total_saved",
        Decimal("0.00"),
    )

    total_debt = debt_summary.get(
        "total_outstanding",
        Decimal("0.00"),
    )

    score_data = calculate_health_score(
        total_income=summary["total_income"],
        total_expenses=summary["total_expenses"],
        total_savings=total_savings,
        total_debt=total_debt,
    )

    # Reuse the existing recommendation and risk-analysis engine.
    recommendation_data = get_financial_recommendations(
        db=db,
        user_id=current_user.id,
    )

    # Preserve the existing score fields and add the complete
    # recommendation response.
    return {
        **score_data,
        **recommendation_data,
    }
