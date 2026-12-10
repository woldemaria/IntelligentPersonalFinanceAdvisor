
from datetime import date
from decimal import Decimal
from math import cos, pi, sin
from typing import Any


FEATURE_NAMES = [
    "lag_1",
    "lag_2",
    "lag_3",
    "rolling_average_3",
    "month_sin",
    "month_cos",
]


def _expense_amount(record: dict[str, Any]) -> float:
    """Convert a monthly expense amount into a non-negative float."""
    amount = float(Decimal(str(record["total_expenses"])))

    if amount < 0:
        raise ValueError("Monthly expenses cannot be negative.")

    return amount


def _validate_history(
    monthly_history: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Validate and sort monthly expense records."""
    if not monthly_history:
        return []

    normalized = []

    for record in monthly_history:
        year = int(record["year"])
        month = int(record["month"])

        if month < 1 or month > 12:
            raise ValueError("Each record must contain a valid month.")

        normalized.append({
            "year": year,
            "month": month,
            "period": record.get(
                "period",
                f"{year:04d}-{month:02d}",
            ),
            "total_expenses": _expense_amount(record),
        })

    normalized.sort(key=lambda item: (item["year"], item["month"]))

    return normalized


def _get_next_month(year: int, month: int) -> tuple[int, int]:
    """Return the year and month immediately after the given month."""
    if month == 12:
        return year + 1, 1

    return year, month + 1


def _build_features(
    previous_amounts: list[float],
    target_month: int,
) -> dict[str, float]:
    """Build numerical features using only previous monthly expenses."""
    if len(previous_amounts) < 3:
        raise ValueError(
            "At least three previous months are required."
        )

    lag_1 = previous_amounts[-1]
    lag_2 = previous_amounts[-2]
    lag_3 = previous_amounts[-3]

    rolling_average_3 = (
        lag_1 + lag_2 + lag_3
    ) / 3.0

    month_angle = 2.0 * pi * (target_month - 1) / 12.0

    return {
        "lag_1": lag_1,
        "lag_2": lag_2,
        "lag_3": lag_3,
        "rolling_average_3": rolling_average_3,
        "month_sin": sin(month_angle),
        "month_cos": cos(month_angle),
    }


def create_training_dataset(
    monthly_history: list[dict[str, Any]],
) -> dict[str, Any]:
    """
    Convert monthly expense history into supervised training data.

    Each target month is predicted using only the three months
    immediately preceding it.
    """
    history = _validate_history(monthly_history)

    features: list[list[float]] = []
    targets: list[float] = []
    periods: list[str] = []

    for index in range(3, len(history)):
        previous_records = history[:index]

        previous_amounts = [
            record["total_expenses"]
            for record in previous_records
        ]

        target_record = history[index]

        row = _build_features(
            previous_amounts=previous_amounts,
            target_month=target_record["month"],
        )

        features.append([
            row[name] for name in FEATURE_NAMES
        ])

        targets.append(target_record["total_expenses"])
        periods.append(target_record["period"])

    return {
        "feature_names": FEATURE_NAMES.copy(),
        "features": features,
        "targets": targets,
        "periods": periods,
        "sample_count": len(features),
    }


def create_next_month_features(
    monthly_history: list[dict[str, Any]],
) -> dict[str, Any] | None:
    """
    Build features for predicting the month after the latest record.

    Returns None when fewer than three months of history exist.
    """
    history = _validate_history(monthly_history)

    if len(history) < 3:
        return None

    latest = history[-1]

    next_year, next_month = _get_next_month(
        latest["year"],
        latest["month"],
    )

    previous_amounts = [
        record["total_expenses"]
        for record in history[-3:]
    ]

    feature_dict = _build_features(
        previous_amounts=previous_amounts,
        target_month=next_month,
    )

    return {
        "feature_names": FEATURE_NAMES.copy(),
        "features": [
            feature_dict[name] for name in FEATURE_NAMES
        ],
        "feature_values": feature_dict,
        "target_period": f"{next_year:04d}-{next_month:02d}",
    }
