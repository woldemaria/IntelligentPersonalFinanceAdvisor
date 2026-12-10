
import logging
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.permissions import get_current_active_user
from app.database.session import get_db
from app.schemas.financial_recommendation_history import (
    FinancialRecommendationHistoryDetailResponse,
    FinancialRecommendationHistoryListResponse,
    RecommendationHistoryComparisonResponse,
)
from app.services.financial_recommendation_history_service import (
    compare_recommendation_history,
    get_recommendation_history,
    get_recommendation_history_by_id,
    save_recommendation_history,
)

logger = logging.getLogger(__name__)

router = APIRouter()


class RecommendationHistoryCreateRequest(BaseModel):
    """Request body for saving a recommendation snapshot."""

    recommendation_data: dict[str, Any] = Field(
        ...,
        description="Complete financial recommendation result.",
    )


class RecommendationHistoryCompareRequest(BaseModel):
    """Request body for comparing two historical snapshots."""

    older_history_id: int = Field(gt=0)
    newer_history_id: int = Field(gt=0)


@router.post(
    "/",
    response_model=FinancialRecommendationHistoryDetailResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Save financial recommendation history",
)
def create_recommendation_history(
    request: RecommendationHistoryCreateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user),
):
    try:
        history = save_recommendation_history(
            db=db,
            user_id=current_user.id,
            recommendation_data=request.recommendation_data,
        )
        return history

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        logger.exception("Failed to save recommendation history.")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to save recommendation history.",
        ) from exc


@router.get(
    "/",
    response_model=FinancialRecommendationHistoryListResponse,
    summary="List financial recommendation history",
)
def list_recommendation_history(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user),
):
    try:
        return get_recommendation_history(
            db=db,
            user_id=current_user.id,
            skip=skip,
            limit=limit,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        logger.exception("Failed to retrieve recommendation history.")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve recommendation history.",
        ) from exc


@router.get(
    "/{history_id}",
    response_model=FinancialRecommendationHistoryDetailResponse,
    summary="Get a financial recommendation history snapshot",
)
def get_recommendation_history_detail(
    history_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user),
):
    history = get_recommendation_history_by_id(
        db=db,
        user_id=current_user.id,
        history_id=history_id,
    )

    if history is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recommendation history record not found.",
        )

    return history


@router.post(
    "/compare",
    response_model=RecommendationHistoryComparisonResponse,
    summary="Compare two financial recommendation snapshots",
)
def compare_recommendation_history_endpoint(
    request: RecommendationHistoryCompareRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user),
):
    try:
        return compare_recommendation_history(
            db=db,
            user_id=current_user.id,
            older_history_id=request.older_history_id,
            newer_history_id=request.newer_history_id,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        logger.exception("Failed to compare recommendation history.")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to compare recommendation history.",
        ) from exc
