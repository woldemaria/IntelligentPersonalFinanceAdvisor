
from typing import Any

from app.ai.knowledge.financial_rules import (
    evaluate_financial_rules,
)
from app.ai.knowledge.knowledge_base import (
    get_financial_knowledge,
)


PRIORITY_ORDER = {
    "critical": 0,
    "high": 1,
    "medium": 2,
    "low": 3,
}


def analyze_financial_risks(
    financial_data: dict[str, Any],
) -> list[dict[str, Any]]:
    """
    Analyze financial data and convert triggered rules
    into structured financial risks.
    """

    if not isinstance(financial_data, dict):
        raise ValueError("financial_data must be a dictionary.")

    triggered_rules = evaluate_financial_rules(financial_data)

    risks = []

    for rule in triggered_rules:
        category = rule.get("category", "financial_health")

        risks.append({
            "category": category,
            "priority": rule.get("priority", "low"),
            "title": rule.get(
                "title",
                "Financial risk detected",
            ),
            "description": rule.get(
                "message",
                "A potential financial risk was identified.",
            ),
            "recommended_action": rule.get(
                "action",
                "Review your financial situation.",
            ),
            "rule": rule.get("rule"),
            "financial_guidance": get_financial_knowledge(
                category
            ),
        })

    risks.sort(
        key=lambda risk: PRIORITY_ORDER.get(
            risk["priority"],
            4,
        )
    )

    return risks


def calculate_risk_level(
    risks: list[dict[str, Any]],
) -> str:
    """
    Determine the overall financial risk level.

    Critical takes precedence over high, medium, and low.
    """

    if not risks:
        return "low"

    priorities = [
        risk.get("priority", "low")
        for risk in risks
    ]

    highest_priority = min(
        priorities,
        key=lambda priority: PRIORITY_ORDER.get(
            priority,
            4,
        ),
    )

    if highest_priority not in PRIORITY_ORDER:
        return "low"

    return highest_priority


def generate_risk_summary(
    financial_data: dict[str, Any],
) -> dict[str, Any]:
    """
    Generate a complete financial risk assessment.
    """

    if not isinstance(financial_data, dict):
        raise ValueError("financial_data must be a dictionary.")

    risks = analyze_financial_risks(financial_data)

    risk_level = calculate_risk_level(risks)

    return {
        "risk_level": risk_level,
        "total_risks": len(risks),
        "risks": risks,
        "has_financial_risks": len(risks) > 0,
    }
