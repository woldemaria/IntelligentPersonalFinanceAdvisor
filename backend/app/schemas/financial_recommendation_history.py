
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class FinancialRecommendationHistorySummaryResponse(BaseModel):
    """Summary of a saved financial recommendation snapshot."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    reporting_period: str
    risk_level: str
    recommendation_count: int = Field(ge=0)
    created_at: datetime


class FinancialRecommendationHistoryDetailResponse(
    FinancialRecommendationHistorySummaryResponse
):
    """Complete historical snapshot, including its saved financial data."""

    snapshot_data: dict[str, Any]


class FinancialRecommendationHistoryListResponse(BaseModel):
    """Paginated collection of recommendation history records."""

    total: int = Field(ge=0)
    items: list[FinancialRecommendationHistorySummaryResponse]


class RecommendationHistoryComparisonResponse(BaseModel):
    """Comparison between two saved recommendation snapshots."""

    older_snapshot_id: int
    newer_snapshot_id: int

    older_created_at: datetime
    newer_created_at: datetime

    previous_risk_level: str
    current_risk_level: str
    risk_level_changed: bool

    previous_recommendation_count: int = Field(ge=0)
    current_recommendation_count: int = Field(ge=0)
    recommendation_count_changed: bool

    added_recommendations: list[dict[str, Any]] = Field(
        default_factory=list
    )

    removed_recommendations: list[dict[str, Any]] = Field(
        default_factory=list
    )

    retained_recommendations: list[dict[str, Any]] = Field(
        default_factory=list
    )

    previous_financial_snapshot: dict[str, Any] = Field(
        default_factory=dict
    )

    current_financial_snapshot: dict[str, Any] = Field(
        default_factory=dict
    )
