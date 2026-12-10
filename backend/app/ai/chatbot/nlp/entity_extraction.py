import re
from datetime import datetime
from decimal import Decimal, InvalidOperation


AMOUNT_PATTERN = re.compile(
    r"(?<![\w/.-])"
    r"(?:(?:ETB|USD|EUR|GBP|birr|birrs|dollars?|euros?|pounds?)\s*|"
    r"[$€£]\s*)?"
    r"(-?\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?|-?\d+(?:\.\d{1,2})?)"
    r"(?![\w/.-])",
    re.IGNORECASE,
)

PERCENTAGE_PATTERN = re.compile(
    r"(?<!\w)(\d+(?:\.\d+)?)\s*(?:%|percent|percentage)(?!\w)",
    re.IGNORECASE,
)

CURRENCY_PATTERNS = {
    "ETB": ("ETB", "birr", "birrs", "ብር"),
    "USD": ("USD", "$", "dollar", "dollars"),
    "EUR": ("EUR", "€", "euro", "euros"),
    "GBP": ("GBP", "£", "pound", "pounds"),
}

PERIOD_KEYWORDS = {
    "daily": ("daily", "per day", "every day", "each day"),
    "weekly": ("weekly", "per week", "every week", "each week"),
    "monthly": ("monthly", "per month", "every month", "each month"),
    "yearly": (
        "yearly",
        "annually",
        "annual",
        "per year",
        "every year",
    ),
}

MONTHS = (
    "january", "february", "march", "april",
    "may", "june", "july", "august",
    "september", "october", "november", "december",
)

MONTH_PATTERN = "|".join(MONTHS)

DATE_PATTERNS = (
    re.compile(r"\b\d{4}-\d{2}-\d{2}\b"),
    re.compile(r"\b\d{1,2}/\d{1,2}/\d{4}\b"),
    re.compile(r"\b\d{1,2}-\d{1,2}-\d{4}\b"),
    re.compile(
        rf"\b(?:{MONTH_PATTERN})\s+\d{{1,2}}(?:,\s*\d{{4}})?\b",
        re.IGNORECASE,
    ),
    re.compile(
        rf"\b\d{{1,2}}\s+(?:{MONTH_PATTERN})(?:\s+\d{{4}})?\b",
        re.IGNORECASE,
    ),
)


def _is_valid_date(value: str) -> str | None:
    """Validate and normalize a recognized date to ISO format."""
    formats = (
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%m/%d/%Y",
        "%d-%m-%Y",
        "%B %d, %Y",
        "%B %d",
        "%d %B %Y",
        "%d %B",
    )

    for fmt in formats:
        try:
            parsed = datetime.strptime(value, fmt).date()
            return parsed.isoformat()
        except ValueError:
            continue

    return None


def extract_amounts(text: str) -> list[Decimal]:
    """Extract financial amounts without dates or percentages."""
    if not isinstance(text, str) or not text.strip():
        return []

    excluded_spans = [
        match.span()
        for pattern in DATE_PATTERNS
        for match in pattern.finditer(text)
    ]

    excluded_spans.extend(
        match.span()
        for match in PERCENTAGE_PATTERN.finditer(text)
    )

    amounts: list[Decimal] = []

    for match in AMOUNT_PATTERN.finditer(text):
        overlaps_excluded = any(
            match.start() < end and match.end() > start
            for start, end in excluded_spans
        )

        if overlaps_excluded:
            continue

        raw_amount = match.group(1).replace(",", "")

        try:
            amount = Decimal(raw_amount)

            if amount.is_finite():
                amounts.append(amount)

        except InvalidOperation:
            continue

    return amounts


def extract_currency(text: str) -> str | None:
    """Detect a supported currency mentioned in the message."""
    if not isinstance(text, str):
        return None

    lowered = text.casefold()

    for currency, patterns in CURRENCY_PATTERNS.items():
        for pattern in patterns:
            if pattern in ("$", "€", "£"):
                if pattern in text:
                    return currency
            elif re.search(
                rf"(?<!\w){re.escape(pattern.casefold())}(?!\w)",
                lowered,
            ):
                return currency

    return None


def extract_period(text: str) -> str | None:
    """Detect a financial time period."""
    if not isinstance(text, str):
        return None

    lowered = text.casefold()

    for period, keywords in PERIOD_KEYWORDS.items():
        for keyword in keywords:
            if re.search(
                rf"(?<!\w){re.escape(keyword)}(?!\w)",
                lowered,
            ):
                return period

    return None


def extract_percentages(text: str) -> list[Decimal]:
    """Extract percentages such as 5%, 12.5 percent, and 8 percentage."""
    if not isinstance(text, str):
        return []

    percentages: list[Decimal] = []

    for match in PERCENTAGE_PATTERN.finditer(text):
        try:
            value = Decimal(match.group(1))

            if value.is_finite():
                percentages.append(value)

        except InvalidOperation:
            continue

    return percentages


def extract_dates(text: str) -> list[str]:
    """Extract recognizable calendar dates and normalize them to ISO format."""
    if not isinstance(text, str):
        return []

    extracted: list[str] = []

    for pattern in DATE_PATTERNS:
        for match in pattern.finditer(text):
            normalized = _is_valid_date(match.group(0))

            if normalized and normalized not in extracted:
                extracted.append(normalized)

    return extracted


def extract_entities(text: str) -> dict:
    """Extract structured financial entities from user text."""
    if not isinstance(text, str):
        text = ""

    currency = extract_currency(text)

    return {
        "amounts": extract_amounts(text),
        "currency": currency,
        "has_currency": currency is not None,
        "period": extract_period(text),
        "percentages": extract_percentages(text),
        "dates": extract_dates(text),
    }
