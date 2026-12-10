import re
import unicodedata
from typing import Literal


Intent = Literal[
    "budget_query",
    "savings_query",
    "debt_query",
    "spending_query",
    "general_finance",
]


KEYWORDS: dict[Intent, tuple[str, ...]] = {
    "budget_query": (
        "budget allocation",
        "allocated budget",
        "spending limit",
        "create a budget",
        "make a budget",
        "monthly budget",
        "budget planning",
        "budget",
        "budgets",
        "budgeting",
        "በጀት",
        "የወር በጀት",
    ),
    "savings_query": (
        "emergency fund",
        "savings goal",
        "save money",
        "increase my savings",
        "build my savings",
        "saving",
        "savings",
        "save",
        "ቁጠባ",
        "መቆጠብ",
        "ገንዘብ መቆጠብ",
    ),
    "debt_query": (
        "loan repayment",
        "pay off debt",
        "pay off loan",
        "debt management",
        "credit card debt",
        "interest payment",
        "repayment",
        "repay",
        "borrowing",
        "borrow",
        "installment",
        "debt",
        "debts",
        "loan",
        "loans",
        "owing",
        "owe",
        "ብድር",
        "ዕዳ",
        "እዳ",
        "መክፈል",
    ),
    "spending_query": (
        "monthly expenses",
        "track my expenses",
        "track spending",
        "spending habits",
        "cash outflow",
        "expenditure",
        "transaction",
        "transactions",
        "purchases",
        "purchase",
        "expenses",
        "expense",
        "spending",
        "spent",
        "spend",
        "ወጪ",
        "ወጪዎች",
    ),
}


def _normalize_text(text: str) -> str:
    """Normalize user text before matching financial keywords."""
    normalized = unicodedata.normalize("NFKC", text).casefold()
    normalized = re.sub(r"[^\w\s]", " ", normalized)
    return " ".join(normalized.split())


def _contains_keyword(text: str, keyword: str) -> bool:
    """Match complete English words or normalized Amharic phrases."""
    normalized_keyword = _normalize_text(keyword)

    if not normalized_keyword:
        return False

    if any("\u1200" <= char <= "\u137F" for char in normalized_keyword):
        return normalized_keyword in text

    pattern = rf"(?<!\w){re.escape(normalized_keyword)}(?!\w)"
    return re.search(pattern, text) is not None


def detect_intent(text: str) -> Intent:
    """
    Detect the strongest financial intent.

    Multi-word phrases receive more weight than individual keywords.
    Existing intent names and the public function interface are preserved.
    """
    if not isinstance(text, str) or not text.strip():
        return "general_finance"

    normalized_text = _normalize_text(text)

    if not normalized_text:
        return "general_finance"

    scores: dict[Intent, int] = {
        "budget_query": 0,
        "savings_query": 0,
        "debt_query": 0,
        "spending_query": 0,
    }

    for intent, keywords in KEYWORDS.items():
        for keyword in keywords:
            if _contains_keyword(normalized_text, keyword):
                word_count = len(keyword.split())
                scores[intent] += 1 + word_count

    if not any(scores.values()):
        return "general_finance"

    priority: tuple[Intent, ...] = (
        "budget_query",
        "savings_query",
        "debt_query",
        "spending_query",
    )

    return max(priority, key=lambda intent: scores[intent])
