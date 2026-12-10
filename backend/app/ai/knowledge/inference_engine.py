
from typing import Any

from app.ai.knowledge.risk_analyzer import (
    analyze_financial_risks,
    generate_risk_summary,
)


PRIORITY_ORDER = {
    "critical": 0,
    "high": 1,
    "medium": 2,
    "low": 3,
}


def _sort_by_priority(
    recommendations: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Sort recommendations from highest to lowest priority."""

    return sorted(
        recommendations,
        key=lambda item: PRIORITY_ORDER.get(
            item.get("priority", "low"),
            4,
        ),
    )


def _build_suggested_actions(
    recommendations: list[dict[str, Any]],
) -> list[dict[str, str]]:
    """Extract unique actions from recommendations."""

    actions = []
    seen = set()

    for recommendation in recommendations:
        category = recommendation.get("category", "general")
        action = recommendation.get("recommended_action")

        if not action:
            continue

        key = (category, action)

        if key in seen:
            continue

        seen.add(key)

        actions.append({
            "category": category,
            "action": action,
        })

    return actions


def generate_recommendations(
    financial_data: dict[str, Any],
) -> dict[str, Any]:
    """
    Generate personalized financial recommendations.

    Uses the financial risk analyzer to identify problems,
    prioritize recommendations, and produce actionable guidance.
    """

    if not isinstance(financial_data, dict):
        raise ValueError("financial_data must be a dictionary.")

    risk_assessment = generate_risk_summary(financial_data)

    risks = risk_assessment.get("risks", [])

    recommendations = []

    for risk in risks:
        recommendation = {
            "category": risk.get("category", "general"),
            "priority": risk.get("priority", "low"),
            "title": risk.get(
                "title",
                "Financial recommendation",
            ),
            "description": risk.get(
                "description",
                "Review your financial situation.",
            ),
            "recommended_action": risk.get(
                "recommended_action",
                "Review your financial records and spending.",
            ),
            "rule": risk.get("rule"),
            "supporting_guidance": risk.get(
                "financial_guidance"
            ),
        }

        recommendations.append(recommendation)

    # Sort recommendations by urgency.
    recommendations = _sort_by_priority(recommendations)

    # Provide general guidance when no specific risk is detected.
    if not recommendations:
        recommendations.append({
            "category": "financial_health",
            "priority": "low",
            "title": "Maintain your financial health",
            "description": (
                "No significant financial risks were identified "
                "from the available financial information."
            ),
            "recommended_action": (
                "Continue tracking income and expenses, "
                "maintain a realistic budget, and review "
                "your savings goals regularly."
            ),
            "rule": "general_financial_guidance",
            "supporting_guidance": None,
        })

    suggested_actions = _build_suggested_actions(
        recommendations
    )

    return {
        "risk_assessment": risk_assessment,
        "total_recommendations": len(recommendations),
        "recommendations": recommendations,
        "suggested_actions": suggested_actions,
    }


def get_recommendations_by_category(
    financial_data: dict[str, Any],
    category: str,
) -> list[dict[str, Any]]:
    """Return recommendations belonging to one category."""

    if not isinstance(category, str) or not category.strip():
        raise ValueError("A valid recommendation category is required.")

    result = generate_recommendations(financial_data)

    normalized_category = category.strip().lower()

    return [
        recommendation
        for recommendation in result["recommendations"]
        if recommendation["category"].lower() == normalized_category
    ]


def get_high_priority_recommendations(
    financial_data: dict[str, Any],
) -> list[dict[str, Any]]:
    """Return only critical and high-priority recommendations."""

    result = generate_recommendations(financial_data)

    return [
        recommendation
        for recommendation in result["recommendations"]
        if recommendation["priority"] in ("critical", "high")
    ]
