
from typing import Any

from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from app.models.financial_recommendation_history import (
    FinancialRecommendationHistory,
)


def save_recommendation_history(
    db: Session,
    user_id: int,
    recommendation_data: dict[str, Any],
) -> FinancialRecommendationHistory:
    """
    Save a complete financial recommendation result as a historical snapshot.
    """

    if not isinstance(recommendation_data, dict):
        raise ValueError("Recommendation data must be a dictionary.")

    risk_assessment = recommendation_data.get("risk_assessment") or {}
    financial_snapshot = recommendation_data.get("financial_snapshot") or {}
    recommendations = recommendation_data.get("recommendations") or []

    if not isinstance(risk_assessment, dict):
        raise ValueError("Risk assessment must be a dictionary.")

    if not isinstance(financial_snapshot, dict):
        raise ValueError("Financial snapshot must be a dictionary.")

    if not isinstance(recommendations, list):
        raise ValueError("Recommendations must be a list.")

    snapshot_data = jsonable_encoder(recommendation_data)

    risk_level = risk_assessment.get("risk_level", "low")

    if not isinstance(risk_level, str):
        risk_level = "low"

    reporting_period = recommendation_data.get(
        "reporting_period",
        "all_recorded_transactions",
    )

    if not isinstance(reporting_period, str):
        reporting_period = "all_recorded_transactions"

    history = FinancialRecommendationHistory(
        user_id=user_id,
        reporting_period=reporting_period,
        risk_level=risk_level,
        recommendation_count=len(recommendations),
        snapshot_data=snapshot_data,
    )

    try:
        db.add(history)
        db.commit()
        db.refresh(history)
        return history
    except Exception:
        db.rollback()
        raise


def get_recommendation_history(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 20,
) -> dict[str, Any]:
    """Return a user's recommendation history with pagination."""

    if skip < 0:
        raise ValueError("Skip cannot be negative.")

    if limit < 1 or limit > 100:
        raise ValueError("Limit must be between 1 and 100.")

    query = db.query(FinancialRecommendationHistory).filter(
        FinancialRecommendationHistory.user_id == user_id
    )

    total = query.count()

    records = (
        query.order_by(
            FinancialRecommendationHistory.created_at.desc(),
            FinancialRecommendationHistory.id.desc(),
        )
        .offset(skip)
        .limit(limit)
        .all()
    )

    return {
        "total": total,
        "items": records,
    }


def get_recommendation_history_by_id(
    db: Session,
    user_id: int,
    history_id: int,
) -> FinancialRecommendationHistory | None:
    """Retrieve one historical snapshot belonging to the specified user."""

    return (
        db.query(FinancialRecommendationHistory)
        .filter(
            FinancialRecommendationHistory.id == history_id,
            FinancialRecommendationHistory.user_id == user_id,
        )
        .first()
    )


def _recommendation_key(
    recommendation: dict[str, Any],
) -> tuple[str, str, str]:
    """
    Build a stable comparison key for a recommendation.

    Rule identifiers are preferred because recommendation descriptions
    may change as financial circumstances change.
    """

    rule = recommendation.get("rule")

    if rule:
        return (
            str(recommendation.get("category", "")),
            str(rule),
            "",
        )

    return (
        str(recommendation.get("category", "")),
        str(recommendation.get("title", "")),
        str(recommendation.get("recommended_action", "")),
    )


def compare_recommendation_history(
    db: Session,
    user_id: int,
    older_history_id: int,
    newer_history_id: int,
) -> dict[str, Any]:
    """Compare recommendations and financial snapshots from two records."""

    if older_history_id == newer_history_id:
        raise ValueError("Choose two different history records.")

    older = get_recommendation_history_by_id(
        db,
        user_id,
        older_history_id,
    )

    newer = get_recommendation_history_by_id(
        db,
        user_id,
        newer_history_id,
    )

    if older is None or newer is None:
        raise ValueError("One or both history records were not found.")

    older_data = older.snapshot_data or {}
    newer_data = newer.snapshot_data or {}

    older_recommendations = older_data.get("recommendations") or []
    newer_recommendations = newer_data.get("recommendations") or []

    if not isinstance(older_recommendations, list):
        older_recommendations = []

    if not isinstance(newer_recommendations, list):
        newer_recommendations = []

    older_map = {
        _recommendation_key(item): item
        for item in older_recommendations
        if isinstance(item, dict)
    }

    newer_map = {
        _recommendation_key(item): item
        for item in newer_recommendations
        if isinstance(item, dict)
    }

    older_keys = set(older_map)
    newer_keys = set(newer_map)

    added = [
        newer_map[key]
        for key in newer_map
        if key not in older_keys
    ]

    removed = [
        older_map[key]
        for key in older_map
        if key not in newer_keys
    ]

    retained = [
        newer_map[key]
        for key in newer_map
        if key in older_keys
    ]

    previous_risk_level = older.risk_level
    current_risk_level = newer.risk_level

    return {
        "older_snapshot_id": older.id,
        "newer_snapshot_id": newer.id,
        "older_created_at": older.created_at,
        "newer_created_at": newer.created_at,
        "previous_risk_level": previous_risk_level,
        "current_risk_level": current_risk_level,
        "risk_level_changed": (
            previous_risk_level != current_risk_level
        ),
        "previous_recommendation_count": older.recommendation_count,
        "current_recommendation_count": newer.recommendation_count,
        "recommendation_count_changed": (
            older.recommendation_count != newer.recommendation_count
        ),
        "added_recommendations": added,
        "removed_recommendations": removed,
        "retained_recommendations": retained,
        "previous_financial_snapshot": older_data.get(
            "financial_snapshot", {}
        ),
        "current_financial_snapshot": newer_data.get(
            "financial_snapshot", {}
        ),
    }
