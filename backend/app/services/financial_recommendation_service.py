
"""
Financial recommendation service.

Collects actual user financial information, generates
recommendations, and explains the reasons behind them.
"""

from decimal import Decimal
from typing import Any

from sqlalchemy.orm import Session

from app.services.financial_metrics_service import (
    get_monthly_financial_metrics,
)
from app.services.report_service import get_financial_summary
from app.services.budget_service import get_total_budget_summary
from app.services.savings_service import get_savings_summary
from app.services.debt_service import get_debt_summary
from app.services.financial_explanation_service import (
    explain_financial_recommendations,
)

from app.ai.knowledge.inference_engine import (
    generate_recommendations,
)


def _decimal(value: Any) -> Decimal:
    """Safely convert a value into Decimal."""

    if value is None:
        return Decimal("0.00")

    return Decimal(str(value))


def get_financial_recommendations(
    db: Session,
    user_id: int,
) -> dict[str, Any]:
    """
    Generate personalized financial recommendations
    using the user's actual financial records.
    """

    if user_id <= 0:
        raise ValueError("A valid user ID is required.")

    # Retrieve monthly financial metrics.
    monthly_metrics = get_monthly_financial_metrics(
        db=db,
        user_id=user_id,
    )

    # Retrieve cumulative financial information.
    financial_summary = get_financial_summary(
        db=db,
        user_id=user_id,
    )

    budget_summary = get_total_budget_summary(
        db=db,
        user_id=user_id,
    )

    savings_summary = get_savings_summary(
        db=db,
        user_id=user_id,
    )

    debt_summary = get_debt_summary(
        db=db,
        user_id=user_id,
    )

    # Convert financial amounts safely.
    total_income = _decimal(
        financial_summary.get("total_income")
    )

    total_expenses = _decimal(
        financial_summary.get("total_expenses")
    )

    total_budget = _decimal(
        budget_summary.get("total_budget")
    )

    total_budget_spent = _decimal(
        budget_summary.get("total_spent")
    )

    total_saved = _decimal(
        savings_summary.get("total_saved")
    )

    total_outstanding = _decimal(
        debt_summary.get("total_outstanding")
    )

    # Calculate budget utilization.
    budget_utilization = None

    if total_budget > 0:
        budget_utilization = (
            total_budget_spent / total_budget
        )

    # Build financial data for the inference engine.
    # Cumulative and monthly figures remain separate.
    financial_data = {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "net_balance": total_income - total_expenses,
        "total_saved": monthly_metrics["total_savings"],
        "total_outstanding": total_outstanding,
        "budget_utilization": budget_utilization,

        "monthly_income": monthly_metrics["monthly_income"],
        "monthly_expenses": monthly_metrics["monthly_expenses"],
        "monthly_balance": monthly_metrics["monthly_balance"],
        "monthly_savings_rate": monthly_metrics[
            "monthly_savings_rate"
        ],
        "monthly_transaction_count": monthly_metrics[
            "monthly_transaction_count"
        ],
    }

    # Generate risk assessments and recommendations.
    recommendation_result = generate_recommendations(
        financial_data
    )

    recommendations = recommendation_result[
        "recommendations"
    ]

    # Explain every generated recommendation.
    explained_recommendations = (
        explain_financial_recommendations(
            recommendations=recommendations,
            financial_data=financial_data,
        )
    )

    return {
        "user_id": user_id,
        "reporting_period": "all_recorded_transactions",

        "financial_snapshot": {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_balance": total_income - total_expenses,
            "transaction_count": financial_summary.get(
                "transaction_count", 0
            ),
            "total_budget": total_budget,
            "total_budget_spent": total_budget_spent,
            "total_budget_remaining": _decimal(
                budget_summary.get("total_remaining")
            ),
            "budget_utilization": budget_utilization,
            "total_saved": total_saved,
            "total_savings_goals": savings_summary.get(
                "total_goals", 0
            ),
            "active_savings_goals": savings_summary.get(
                "active_goals", 0
            ),
            "total_outstanding_debt": total_outstanding,
            "active_debts": debt_summary.get(
                "active_debts", 0
            ),
        },

        "monthly_metrics": monthly_metrics,

        "risk_assessment": recommendation_result[
            "risk_assessment"
        ],

        "total_recommendations": len(
            explained_recommendations
        ),

        "recommendations": explained_recommendations,

        "suggested_actions": recommendation_result[
            "suggested_actions"
        ],
    }
