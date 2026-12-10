from decimal import Decimal


def calculate_health_score(
    total_income: Decimal,
    total_expenses: Decimal,
    total_savings: Decimal,
    total_debt: Decimal,
) -> dict:
    """Calculate a simple financial health score from 0 to 100."""

    if total_income <= 0:
        return {
            "score": 0,
            "rating": "poor",
            "details": "No income recorded.",
        }

    expense_ratio = total_expenses / total_income
    savings_ratio = total_savings / total_income
    debt_ratio = total_debt / total_income

    score = Decimal("100")

    if expense_ratio > Decimal("0.8"):
        score -= Decimal("30")
    elif expense_ratio > Decimal("0.6"):
        score -= Decimal("15")

    if savings_ratio < Decimal("0.1"):
        score -= Decimal("20")
    elif savings_ratio < Decimal("0.2"):
        score -= Decimal("10")

    if debt_ratio > Decimal("0.5"):
        score -= Decimal("25")
    elif debt_ratio > Decimal("0.3"):
        score -= Decimal("10")

    score = max(Decimal("0"), min(Decimal("100"), score))

    if score >= Decimal("80"):
        rating = "excellent"
    elif score >= Decimal("60"):
        rating = "good"
    elif score >= Decimal("40"):
        rating = "fair"
    else:
        rating = "poor"

    return {
        "score": int(score),
        "rating": rating,
        "expense_ratio": expense_ratio,
        "savings_ratio": savings_ratio,
        "debt_ratio": debt_ratio,
    }
