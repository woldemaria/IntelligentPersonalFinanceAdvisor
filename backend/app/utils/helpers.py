
import json
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any, Iterable


def to_decimal(
    value: Any,
    default: Decimal | None = None,
) -> Decimal | None:
    """Safely convert a value to Decimal."""

    if value is None or isinstance(value, bool):
        return default

    try:
        result = Decimal(str(value))

        if not result.is_finite():
            return default

        return result

    except (InvalidOperation, ValueError, TypeError):
        return default


def safe_int(
    value: Any,
    default: int = 0,
) -> int:
    """Safely convert a value to an integer."""

    try:
        if value is None or isinstance(value, bool):
            return default

        return int(value)

    except (ValueError, TypeError, OverflowError):
        return default


def safe_float(
    value: Any,
    default: float = 0.0,
) -> float:
    """Safely convert a value to a float."""

    try:
        if value is None or isinstance(value, bool):
            return default

        result = float(value)

        return result if result == result and abs(result) != float("inf") else default

    except (ValueError, TypeError, OverflowError):
        return default


def normalize_string(
    value: Any,
    lowercase: bool = True,
) -> str:
    """Normalize a string by removing unnecessary whitespace."""

    if value is None:
        return ""

    result = re.sub(r"\s+", " ", str(value)).strip()

    return result.lower() if lowercase else result


def get_dict_value(
    data: dict[str, Any] | None,
    key: str,
    default: Any = None,
) -> Any:
    """Safely retrieve a value from a dictionary."""

    if not isinstance(data, dict):
        return default

    return data.get(key, default)


def validate_pagination(
    skip: int = 0,
    limit: int = 20,
    maximum_limit: int = 100,
) -> tuple[int, int]:
    """Validate pagination parameters."""

    if skip < 0:
        raise ValueError("Skip cannot be negative.")

    if maximum_limit < 1:
        raise ValueError("Maximum limit must be positive.")

    if limit < 1 or limit > maximum_limit:
        raise ValueError(
            f"Limit must be between 1 and {maximum_limit}."
        )

    return skip, limit


def remove_empty_values(
    data: dict[str, Any],
    remove_none: bool = True,
    remove_empty_strings: bool = True,
) -> dict[str, Any]:
    """Remove unwanted empty dictionary values."""

    cleaned = {}

    for key, value in data.items():
        if remove_none and value is None:
            continue

        if (
            remove_empty_strings
            and isinstance(value, str)
            and not value.strip()
        ):
            continue

        cleaned[key] = value

    return cleaned


def serialize_json_value(value: Any) -> Any:
    """Convert common Python objects into JSON-compatible values."""

    if isinstance(value, Decimal):
        return float(value)

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, dict):
        return {
            str(key): serialize_json_value(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple, set)):
        return [
            serialize_json_value(item)
            for item in value
        ]

    if isinstance(value, (str, int, float, bool)) or value is None:
        return value

    if hasattr(value, "model_dump"):
        return serialize_json_value(value.model_dump())

    return str(value)


def safe_json_dumps(
    data: Any,
    indent: int | None = None,
) -> str:
    """Serialize data into JSON safely."""

    return json.dumps(
        serialize_json_value(data),
        ensure_ascii=False,
        indent=indent,
        allow_nan=False,
    )


def calculate_average(
    values: Iterable[Any],
) -> Decimal:
    """Calculate the average of valid numeric values."""

    numbers = [
        converted
        for value in values
        if (converted := to_decimal(value)) is not None
    ]

    if not numbers:
        return Decimal("0")

    return sum(numbers, Decimal("0")) / Decimal(len(numbers))


def calculate_total(
    values: Iterable[Any],
) -> Decimal:
    """Calculate the total of valid numeric values."""

    numbers = [
        converted
        for value in values
        if (converted := to_decimal(value)) is not None
    ]

    return sum(numbers, Decimal("0"))


def percentage_change(
    previous_value: Any,
    current_value: Any,
) -> Decimal:
    """Calculate percentage change between two values."""

    previous = to_decimal(previous_value, Decimal("0"))
    current = to_decimal(current_value, Decimal("0"))

    if previous == 0:
        return Decimal("0") if current == 0 else Decimal("100")

    return (
        (current - previous)
        / abs(previous)
    ) * Decimal("100")


def truncate_string(
    value: Any,
    max_length: int = 255,
    suffix: str = "...",
) -> str:
    """Truncate a string without exceeding the maximum length."""

    if max_length < 0:
        raise ValueError("Maximum length cannot be negative.")

    text = str(value) if value is not None else ""

    if len(text) <= max_length:
        return text

    if max_length <= len(suffix):
        return suffix[:max_length]

    return text[:max_length - len(suffix)] + suffix
