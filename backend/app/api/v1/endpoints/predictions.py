
import logging
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.ai.prediction.predict_spending import (
    predict_next_month_spending,
)
from app.core.permissions import get_current_active_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.prediction import SpendingPredictionResponse


logger = logging.getLogger(__name__)

router = APIRouter()


@router.get(
    "/next-month",
    response_model=SpendingPredictionResponse,
)
def next_month_prediction(
    reference_date: date | None = Query(
        default=None,
        description=(
            "Reference date used to calculate the next calendar month."
        ),
    ),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Predict the authenticated user's next month's expenses."""
    try:
        return predict_next_month_spending(
            db=db,
            user_id=current_user.id,
            reference_date=reference_date,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        logger.exception(
            "Spending prediction failed for user %s.",
            current_user.id,
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to generate spending prediction.",
        ) from exc
