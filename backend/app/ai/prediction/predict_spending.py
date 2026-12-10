
import math
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy.orm import Session

from app.ai.prediction.data_preprocessing import (
    prepare_monthly_expense_dataset,
)
from app.ai.prediction.feature_engineering import FEATURE_NAMES
from app.ai.prediction.model_loader import load_model_bundle


def _next_calendar_month(reference_date: date) -> tuple[int, int]:
    """Return the next calendar month."""
    if reference_date.month == 12:
        return reference_date.year + 1, 1

    return reference_date.year, reference_date.month + 1


def _build_prediction_features(
    monthly_history: list[dict],
    target_month: int,
) -> list[float]:
    """Build features using the latest three completed months."""
    latest_records = monthly_history[-3:]

    amounts = [
        float(record["total_expenses"])
        for record in latest_records
    ]

    angle = 2.0 * math.pi * (target_month - 1) / 12.0

    feature_values = {
        "lag_1": amounts[-1],
        "lag_2": amounts[-2],
        "lag_3": amounts[-3],
        "rolling_average_3": sum(amounts) / 3.0,
        "month_sin": math.sin(angle),
        "month_cos": math.cos(angle),
    }

    return [
        feature_values[name]
        for name in FEATURE_NAMES
    ]


def predict_next_month_spending(
    db: Session,
    user_id: int,
    reference_date: date | None = None,
) -> dict:
    """
    Predict the next month's expenses for an individual user.

    Uses the user's own trained model when available.
    Falls back to a three-month moving average otherwise.
    """
    if user_id <= 0:
        raise ValueError("user_id must be greater than zero.")

    reference_date = reference_date or date.today()

    target_year, target_month = _next_calendar_month(
        reference_date
    )

    target_period = f"{target_year:04d}-{target_month:02d}"

    monthly_history = prepare_monthly_expense_dataset(
        db=db,
        user_id=user_id,
        months=24,
        reference_date=reference_date,
    )

    sample_size = len(monthly_history)

    if sample_size < 3:
        return {
            "user_id": user_id,
            "predicted_amount": Decimal("0.00"),
            "target_period": target_period,
            "method": "insufficient_history",
            "sample_size": sample_size,
            "message": (
                "At least three completed months of expense "
                "history are required."
            ),
        }

    features = _build_prediction_features(
        monthly_history=monthly_history,
        target_month=target_month,
    )

    model_name = f"spending_prediction_user_{user_id}"

    method = "moving_average"
    model_metadata = {}

    try:
        artifact = load_model_bundle(model_name)

        model = artifact["model"]
        model_metadata = artifact.get("metadata", {})

        saved_features = model_metadata.get("feature_names")

        if saved_features != FEATURE_NAMES:
            raise ValueError(
                "The user's trained model has incompatible features."
            )

        prediction = float(model.predict([features])[0])
        method = "random_forest"

    except FileNotFoundError:
        # Fallback to the user's own latest three completed months.
        prediction = sum(
            float(record["total_expenses"])
            for record in monthly_history[-3:]
        ) / 3.0

    if not math.isfinite(prediction):
        raise ValueError("The prediction model returned an invalid value.")

    prediction = max(0.0, prediction)

    predicted_amount = Decimal(str(prediction)).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )

    return {
        "user_id": user_id,
        "predicted_amount": predicted_amount,
        "target_period": target_period,
        "method": method,
        "sample_size": sample_size,
        "model_name": model_name if method == "random_forest" else None,
        "model_algorithm": model_metadata.get("algorithm"),
        "model_trained_at": model_metadata.get("trained_at"),
        "message": "Monthly spending prediction generated successfully.",
    }
