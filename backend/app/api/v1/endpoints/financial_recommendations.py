
import logging
from typing import Literal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)
from sqlalchemy.orm import Session

from app.core.permissions import get_current_active_user
from app.database.session import get_db

from app.schemas.financial_recommendation import (
    FinancialRecommendationResponse,
)

from app.services.financial_recommendation_service import (
    get_financial_recommendations,
)


logger = logging.getLogger(__name__)

router = APIRouter()


@router.get(
    "/",
    response_model=FinancialRecommendationResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Financial Recommendations",
    description=(
        "Analyze the authenticated user's financial data and return "
        "personalized financial risks, recommendations, explanations, "
        "and suggested actions. Supports category and priority filtering."
    ),
)
def get_recommendations(
    category: str | None = Query(
        default=None,
        min_length=1,
        max_length=50,
        description="Filter by category, such as savings, debt, or budget.",
    ),
    priority: Literal[
        "critical",
        "high",
        "medium",
        "low",
    ] | None = Query(
        default=None,
        description="Filter by recommendation priority.",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user),
):
    try:
        result = get_financial_recommendations(
            db=db,
            user_id=current_user.id,
        )

        # Copy the result to avoid modifying the service's data.
        response = dict(result)

        recommendations = result.get(
            "recommendations",
            [],
        )

        # Apply category filtering.
        if category is not None:
            normalized_category = category.strip().lower()

            if not normalized_category:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Category cannot contain only whitespace.",
                )

            recommendations = [
                item
                for item in recommendations
                if item.get("category", "").lower()
                == normalized_category
            ]

        # Apply priority filtering.
        if priority is not None:
            recommendations = [
                item
                for item in recommendations
                if item.get("priority") == priority
            ]

        # Return the filtered recommendations.
        response["recommendations"] = recommendations
        response["total_recommendations"] = len(
            recommendations
        )

        # Rebuild suggested actions from the filtered results.
        suggested_actions = []
        seen_actions = set()

        for recommendation in recommendations:
            action = recommendation.get(
                "recommended_action"
            )
            action_category = recommendation.get(
                "category",
                "general",
            )

            if not action:
                continue

            action_key = (
                action_category,
                action,
            )

            if action_key in seen_actions:
                continue

            seen_actions.add(action_key)

            suggested_actions.append({
                "category": action_category,
                "action": action,
            })

        response["suggested_actions"] = suggested_actions

        # Risk assessment remains the overall assessment,
        # even when recommendations are filtered.
        return response

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        logger.exception(
            "Failed to generate financial recommendations for user %s",
            current_user.id,
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to generate financial recommendations.",
        ) from exc
