
from datetime import datetime, timezone
from typing import Any

from sklearn.ensemble import RandomForestRegressor

from app.ai.prediction.feature_engineering import (
    create_training_dataset,
)
from app.ai.prediction.model_evaluation import (
    chronological_train_test_split,
    evaluate_model,
)
from app.ai.prediction.model_loader import (
    DEFAULT_MODEL_NAME,
    save_model,
)


MINIMUM_TRAINING_SAMPLES = 5


def train_spending_prediction_model(
    monthly_history: list[dict[str, Any]],
    model_name: str = DEFAULT_MODEL_NAME,
    test_size: float = 0.2,
) -> dict:
    """
    Train and save a monthly spending prediction model.

    Args:
        monthly_history: Chronological monthly expense records.
        model_name: Name used to save the model.
        test_size: Fraction reserved for chronological validation.

    Returns:
        Training status, evaluation metrics, and saved model path.
    """
    dataset = create_training_dataset(monthly_history)

    features = dataset["features"]
    targets = dataset["targets"]
    periods = dataset["periods"]

    sample_count = len(features)

    if sample_count < MINIMUM_TRAINING_SAMPLES:
        raise ValueError(
            f"Not enough training samples. At least "
            f"{MINIMUM_TRAINING_SAMPLES} supervised samples are "
            f"required, but only {sample_count} are available. "
            "Collect more monthly expense history."
        )

    split = chronological_train_test_split(
        features=features,
        targets=targets,
        test_size=test_size,
    )

    # First train a temporary model using earlier months.
    validation_model = RandomForestRegressor(
        n_estimators=200,
        max_depth=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
    )

    validation_model.fit(
        split["X_train"],
        split["y_train"],
    )

    # Evaluate only on later, unseen months.
    evaluation = evaluate_model(
        model=validation_model,
        features=split["X_test"],
        targets=split["y_test"],
    )

    # Train the final production model using all available samples.
    final_model = RandomForestRegressor(
        n_estimators=200,
        max_depth=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
    )

    final_model.fit(features, targets)

    trained_at = datetime.now(timezone.utc).isoformat()

    metadata = {
        "algorithm": "RandomForestRegressor",
        "target": "monthly_expenses",
        "feature_names": dataset["feature_names"],
        "sample_count": sample_count,
        "training_period_start": periods[0],
        "training_period_end": periods[-1],
        "validation_sample_count": evaluation["sample_count"],
        "evaluation_metrics": evaluation,
        "trained_at": trained_at,
    }

    model_path = save_model(
        model=final_model,
        model_name=model_name,
        metadata=metadata,
    )

    return {
        "status": "success",
        "model_name": model_name,
        "algorithm": metadata["algorithm"],
        "sample_count": sample_count,
        "training_samples": len(split["X_train"]),
        "validation_samples": len(split["X_test"]),
        "training_period_start": periods[0],
        "training_period_end": periods[-1],
        "evaluation": evaluation,
        "model_path": model_path,
        "trained_at": trained_at,
    }
