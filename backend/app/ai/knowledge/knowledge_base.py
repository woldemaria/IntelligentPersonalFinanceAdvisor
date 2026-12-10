
from typing import Any


FINANCIAL_KNOWLEDGE: dict[str, dict[str, Any]] = {
    "spending": {
        "title": "Spending Management",
        "description": (
            "Manage expenses carefully to maintain a healthy "
            "balance between income and spending."
        ),
        "principles": [
            "Track every income and expense.",
            "Distinguish essential and discretionary spending.",
            "Review spending patterns regularly.",
            "Avoid unnecessary purchases.",
            "Compare prices before major purchases.",
        ],
        "recommended_actions": [
            "Review monthly spending categories.",
            "Identify expenses that can be reduced.",
            "Set realistic spending limits.",
            "Track daily transactions.",
        ],
        "tips": [
            "Use a spending journal or financial application.",
            "Set a spending limit before shopping.",
            "Review subscriptions and recurring expenses.",
        ],
    },

    "budget": {
        "title": "Budget Planning",
        "description": (
            "A realistic budget helps allocate income, control "
            "expenses, and achieve financial goals."
        ),
        "principles": [
            "Create a budget based on realistic income.",
            "Allocate money to essential expenses first.",
            "Include savings in your budget.",
            "Review and adjust your budget regularly.",
            "Avoid spending beyond allocated limits.",
        ],
        "recommended_actions": [
            "Create a monthly budget.",
            "Compare actual spending with budget allocations.",
            "Adjust unrealistic budget categories.",
            "Monitor budget utilization.",
        ],
        "tips": [
            "Use the 50/30/20 budgeting method as a starting point.",
            "Set aside money for unexpected expenses.",
            "Review your budget at the end of each month.",
        ],
    },

    "savings": {
        "title": "Savings Management",
        "description": (
            "Consistent savings help build financial security "
            "and support long-term financial goals."
        ),
        "principles": [
            "Set realistic savings targets.",
            "Save consistently when income is received.",
            "Monitor progress toward savings goals.",
            "Avoid withdrawing savings for unnecessary purchases.",
            "Increase savings gradually when possible.",
        ],
        "recommended_actions": [
            "Set a monthly savings target.",
            "Automate savings where possible.",
            "Review savings progress regularly.",
            "Reduce avoidable expenses to increase savings.",
        ],
        "tips": [
            "Start with a manageable savings amount.",
            "Separate emergency savings from goal-based savings.",
            "Increase your savings target when your income grows.",
        ],
    },

    "emergency_fund": {
        "title": "Emergency Fund Planning",
        "description": (
            "An emergency fund provides financial protection "
            "against unexpected expenses and income disruptions."
        ),
        "principles": [
            "Build an emergency reserve gradually.",
            "Aim for approximately three to six months "
            "of essential living expenses.",
            "Keep emergency funds accessible.",
            "Use emergency savings only for genuine emergencies.",
            "Replenish the fund after using it.",
        ],
        "recommended_actions": [
            "Calculate your monthly essential expenses.",
            "Set an emergency savings target.",
            "Contribute regularly toward the target.",
            "Review emergency fund coverage periodically.",
        ],
        "tips": [
            "Start with a small achievable emergency savings target.",
            "Keep emergency money separate from everyday spending.",
            "Adjust the target when living expenses change.",
        ],
    },

    "debt": {
        "title": "Debt Management",
        "description": (
            "Effective debt management reduces financial pressure "
            "and supports long-term financial stability."
        ),
        "principles": [
            "Understand outstanding balances and interest rates.",
            "Make required payments on time.",
            "Avoid unnecessary borrowing.",
            "Prioritize expensive debt where appropriate.",
            "Maintain a realistic repayment plan.",
        ],
        "recommended_actions": [
            "List all outstanding debts.",
            "Compare interest rates and repayment terms.",
            "Create a monthly debt repayment plan.",
            "Monitor outstanding balances.",
        ],
        "tips": [
            "Consider the debt avalanche method for high-interest debt.",
            "Consider the debt snowball method for motivation.",
            "Avoid taking new debt to fund unnecessary purchases.",
        ],
    },

    "financial_health": {
        "title": "Financial Health",
        "description": (
            "Financial health depends on income stability, "
            "manageable expenses, savings, budgeting, and debt control."
        ),
        "principles": [
            "Maintain positive cash flow where possible.",
            "Build emergency savings.",
            "Control unnecessary expenses.",
            "Manage debt responsibly.",
            "Review financial goals regularly.",
        ],
        "recommended_actions": [
            "Review your overall financial position monthly.",
            "Monitor income and expenses.",
            "Track savings and debt progress.",
            "Update financial goals when circumstances change.",
        ],
        "tips": [
            "Maintain accurate financial records.",
            "Avoid relying entirely on borrowed money.",
            "Make financial decisions based on your actual cash flow.",
        ],
    },

    "income": {
        "title": "Income Management",
        "description": (
            "Managing income effectively helps maintain financial "
            "stability and prepare for future needs."
        ),
        "principles": [
            "Track all sources of income.",
            "Plan expenses around reliable income.",
            "Prepare for irregular income periods.",
            "Consider opportunities to improve earning capacity.",
            "Avoid increasing spending whenever income increases.",
        ],
        "recommended_actions": [
            "Record income from all sources.",
            "Create a budget using conservative income estimates.",
            "Build savings to manage income interruptions.",
            "Review opportunities for additional income.",
        ],
        "tips": [
            "Prioritize essential expenses during low-income periods.",
            "Avoid committing to expenses based on uncertain income.",
            "Maintain an emergency reserve when possible.",
        ],
    },
}


def get_financial_knowledge(
    category: str,
) -> dict[str, Any]:
    """Return financial knowledge for a category."""

    if not isinstance(category, str) or not category.strip():
        return {}

    normalized_category = category.strip().lower()

    return FINANCIAL_KNOWLEDGE.get(
        normalized_category,
        {},
    ).copy()


def get_all_financial_knowledge() -> dict[str, dict[str, Any]]:
    """Return the complete financial knowledge base."""

    return {
        category: knowledge.copy()
        for category, knowledge in FINANCIAL_KNOWLEDGE.items()
    }


def get_recommended_actions(
    category: str,
) -> list[str]:
    """Return recommended actions for a financial category."""

    knowledge = get_financial_knowledge(category)

    return list(
        knowledge.get("recommended_actions", [])
    )


def search_financial_knowledge(
    keyword: str,
) -> list[dict[str, Any]]:
    """Search financial knowledge by keyword."""

    if not isinstance(keyword, str) or not keyword.strip():
        return []

    normalized_keyword = keyword.strip().lower()
    results = []

    for category, knowledge in FINANCIAL_KNOWLEDGE.items():
        searchable_content = " ".join([
            category,
            str(knowledge.get("title", "")),
            str(knowledge.get("description", "")),
            *knowledge.get("principles", []),
            *knowledge.get("recommended_actions", []),
            *knowledge.get("tips", []),
        ]).lower()

        if normalized_keyword in searchable_content:
            results.append({
                "category": category,
                "title": knowledge["title"],
                "description": knowledge["description"],
                "recommended_actions": list(
                    knowledge["recommended_actions"]
                ),
            })

    return results
