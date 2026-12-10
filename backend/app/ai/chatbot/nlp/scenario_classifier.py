import re
import unicodedata
from typing import Any


SCENARIO_KEYWORDS: dict[str, tuple[str, ...]] = {
    "overspending": (
        "spending beyond my income",
        "spending beyond my limit",
        "expenses are too high",
        "exceeded my budget",
        "spending too much",
        "spent too much",
        "spending more",
        "over budget",
        "overspending",
        "overspend",
        "ወጪዬ በዛ",
        "ከበጀቴ በላይ",
    ),
    "low_savings": (
        "struggling to save",
        "increase my savings",
        "not enough savings",
        "unable to save",
        "cannot save",
        "low savings",
        "not saving",
        "save more",
        "ቁጠባ የለኝም",
        "መቆጠብ አልችልም",
    ),
    "debt_management": (
        "credit card balance",
        "loan repayment",
        "manage my debt",
        "reduce my debt",
        "repay my loan",
        "pay off loan",
        "pay off debt",
        "interest payment",
        "debt",
        "debts",
        "ብድር",
        "ዕዳ",
        "እዳ",
    ),
    "budget_planning": (
        "organize my finances",
        "allocate my income",
        "how should i budget",
        "prepare a budget",
        "monthly budget",
        "create a budget",
        "make a budget",
        "plan my budget",
        "build a budget",
        "budget plan",
        "በጀት ማዘጋጀት",
    ),
    "income_instability": (
        "unpredictable income",
        "income instability",
        "inconsistent salary",
        "my salary is inconsistent",
        "salary is inconsistent",
        "irregular income",
        "my income is irregular",
        "income is irregular",
        "my income is unstable",
        "income is unstable",
        "unstable income",
        "variable income",
        "income decreased",
        "salary decreased",
        "income changes",
        "lost my job",
        "ገቢዬ ይለዋወጣል",
    ),
    "emergency_fund": (
        "unexpected financial problem",
        "emergency savings",
        "emergency fund",
        "financial emergency",
        "unexpected expense",
        "rainy day fund",
        "emergency money",
        "የአደጋ ጊዜ ቁጠባ",
    ),
    "financial_goal": (
        "future financial goal",
        "long term goal",
        "long-term goal",
        "financial goals",
        "financial goal",
        "savings goal",
        "education fund",
        "buy a house",
        "buy a car",
        "save for",
        "saving for",
        "የቁጠባ ግብ",
    ),
    "investment_planning": (
        "investment opportunity",
        "investment strategy",
        "investment plan",
        "where should i invest",
        "invest my money",
        "grow my money",
        "investment",
        "investing",
        "portfolio",
        "ኢንቨስትመንት",
    ),
}


def _normalize_text(text: str) -> str:
    """Normalize text consistently before scenario matching."""
    if not isinstance(text, str):
        return ""

    normalized = unicodedata.normalize("NFKC", text).casefold()
    normalized = re.sub(r"[^\w\s]", " ", normalized)

    return " ".join(normalized.split())


def _keyword_matches(text: str, keyword: str) -> bool:
    """Match complete English words and Amharic expressions."""
    normalized_keyword = _normalize_text(keyword)

    if not normalized_keyword:
        return False

    if any("\u1200" <= char <= "\u137F" for char in normalized_keyword):
        return normalized_keyword in text

    pattern = rf"(?<!\w){re.escape(normalized_keyword)}(?!\w)"

    return re.search(pattern, text) is not None


def _get_scenario_matches(text: str) -> dict[str, list[str]]:
    """Collect matching expressions for each supported scenario."""
    normalized_text = _normalize_text(text)

    if not normalized_text:
        return {}

    matches: dict[str, list[str]] = {}

    for scenario, keywords in SCENARIO_KEYWORDS.items():
        matched = [
            keyword
            for keyword in keywords
            if _keyword_matches(normalized_text, keyword)
        ]

        if matched:
            matches[scenario] = matched

    return matches


def _scenario_score(keywords: list[str]) -> int:
    """Give specific multi-word expressions more weight."""
    return sum(
        1 + len(_normalize_text(keyword).split())
        for keyword in keywords
    )


def classify_scenario(text: str) -> str:
    """
    Identify the strongest matching financial scenario.

    Returns an existing scenario name or 'general_finance'.
    """
    matches = _get_scenario_matches(text)

    if not matches:
        return "general_finance"

    return max(
        matches,
        key=lambda scenario: _scenario_score(matches[scenario]),
    )


def get_scenario_details(text: str) -> dict[str, Any]:
    """Return the detected scenario and matching expressions."""
    matches = _get_scenario_matches(text)

    scenario = (
        max(
            matches,
            key=lambda item: _scenario_score(matches[item]),
        )
        if matches
        else "general_finance"
    )

    return {
        "scenario": scenario,
        "matched_keywords": matches.get(scenario, []),
        "is_specific_scenario": scenario != "general_finance",
    }
