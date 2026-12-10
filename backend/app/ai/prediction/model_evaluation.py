
from math import sqrt
from typing import Sequence


def evaluate_predictions(
    actual_values: Sequence[float],
    predicted_values: Sequence[float],
) -> dict:
    """
    Evaluate predicted monthly expenses against actual expenses.

    Returns MAE, RMSE, MAPE, and R-squared metrics.
    """
    if len(actual_values) != len(predicted_values):
        raise ValueError(
            "Actual and predicted values must have equal lengths."
        )

    if not actual_values:
        raise ValueError("At least one prediction is required.")

    actual = [float(value) for value in actual_values]
    predicted = [float(value) for value in predicted_values]

    if any(value < 0 for value in actual):
        raise ValueError("Actual expenses cannot be negative.")

    if any(value < 0 for value in predicted):
        raise ValueError("Predicted expenses cannot be negative.")

    errors = [
        predicted_value - actual_value
        for actual_value, predicted_value in zip(actual, predicted)
    ]

    absolute_errors = [abs(error) for error in errors]

    mae = sum(absolute_errors) / len(actual)

    mse = sum(error ** 2 for error in errors) / len(actual)
    rmse = sqrt(mse)

    nonzero_actual = [
        (actual_value, predicted_value)
        for actual_value, predicted_value in zip(actual, predicted)
        if actual_value != 0
    ]

    if nonzero_actual:
        mape = (
            sum(
                abs(predicted_value - actual_value) / actual_value
                for actual_value, predicted_value in nonzero_actual
            )
            / len(nonzero_actual)
        ) * 100
    else:
        mape = None

    actual_mean = sum(actual) / len(actual)

    total_variance = sum(
        (value - actual_mean) ** 2
        for value in actual
    )

    residual_variance = sum(error ** 2 for error in errors)

    if total_variance == 0:
        r_squared = None
    else:
        r_squared = 1 - (
            residual_variance / total_variance
        )

    return {
        "sample_count": len(actual),
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "mape": round(mape, 4) if mape is not None else None,
        "r_squared": (
            round(r_squared, 4)
            if r_squared is not None
            else None
        ),
        "mape_sample_count": len(nonzero_actual),
    }


def evaluate_model(
    model,
    features: Sequence[Sequence[float]],
    targets: Sequence[float],
) -> dict:
    """
    Evaluate a fitted model against a chronological validation set.

    The model must implement a predict(features) method.
    """
    if len(features) != len(targets):
        raise ValueError(
            "Features and targets must have equal lengths."
        )

    if not features:
        raise ValueError("Validation features cannot be empty.")

    predictions = model.predict(features)

    return evaluate_predictions(
        actual_values=targets,
        predicted_values=predictions,
    )


def chronological_train_test_split(
    features: Sequence,
    targets: Sequence,
    test_size: float = 0.2,
) -> dict:
    """
    Split time-series data without shuffling.

    Earlier records are used for training and later records
    are reserved for validation.
    """
    if len(features) != len(targets):
        raise ValueError(
            "Features and targets must have equal lengths."
        )

    if len(features) < 2:
        raise ValueError(
            "At least two samples are required for a train/test split."
        )

    if not 0 < test_size < 1:
        raise ValueError("test_size must be between 0 and 1.")

    test_count = max(1, round(len(features) * test_size))
    split_index = len(features) - test_count

    if split_index < 1:
        raise ValueError(
            "Not enough samples for both training and validation."
        )

    return {
        "X_train": list(features[:split_index]),
        "X_test": list(features[split_index:]),
        "y_train": list(targets[:split_index]),
        "y_test": list(targets[split_index:]),
    }
