
import os
import tempfile
from pathlib import Path
from typing import Any

import joblib


# backend/trained_models/
MODEL_DIRECTORY = (
    Path(__file__).resolve().parents[3] / "trained_models"
)

DEFAULT_MODEL_NAME = "spending_prediction"


def _get_model_path(model_name: str) -> Path:
    """Build a safe path for a model artifact."""
    if (
        not model_name
        or model_name in {".", ".."}
        or Path(model_name).name != model_name
        or "/" in model_name
        or "\\" in model_name
    ):
        raise ValueError("Invalid model name.")

    if not model_name.endswith(".joblib"):
        model_name = f"{model_name}.joblib"

    return MODEL_DIRECTORY / model_name


def save_model(
    model: Any,
    model_name: str = DEFAULT_MODEL_NAME,
    metadata: dict | None = None,
) -> str:
    """
    Save a fitted machine-learning model and its metadata.

    The artifact is written to a temporary file first and then
    atomically moved into the models directory.
    """
    if model is None:
        raise ValueError("Cannot save an empty model.")

    MODEL_DIRECTORY.mkdir(parents=True, exist_ok=True)
    model_path = _get_model_path(model_name)

    artifact = {
        "model": model,
        "metadata": metadata or {},
        "model_name": model_name,
    }

    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".joblib",
            prefix=f".{model_path.stem}_",
            dir=MODEL_DIRECTORY,
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)

        joblib.dump(artifact, temporary_path)
        os.replace(temporary_path, model_path)

    except Exception:
        if temporary_path and temporary_path.exists():
            temporary_path.unlink()
        raise

    return str(model_path)


def load_model_bundle(
    model_name: str = DEFAULT_MODEL_NAME,
) -> dict:
    """
    Load a saved model artifact, including its metadata.

    Returns:
        {
            "model": fitted_model,
            "metadata": {...},
            "model_name": "spending_prediction"
        }
    """
    model_path = _get_model_path(model_name)

    if not model_path.is_file():
        raise FileNotFoundError(
            f"Trained model not found: {model_path}"
        )

    artifact = joblib.load(model_path)

    if not isinstance(artifact, dict) or "model" not in artifact:
        raise ValueError("Invalid model artifact format.")

    if artifact["model"] is None:
        raise ValueError("The saved model artifact is empty.")

    artifact.setdefault("metadata", {})
    artifact.setdefault("model_name", model_name)

    return artifact


def load_model(
    model_name: str = DEFAULT_MODEL_NAME,
) -> Any:
    """Load and return only the fitted model."""
    return load_model_bundle(model_name)["model"]


def model_exists(
    model_name: str = DEFAULT_MODEL_NAME,
) -> bool:
    """Check whether a saved model artifact exists."""
    return _get_model_path(model_name).is_file()


def get_model_metadata(
    model_name: str = DEFAULT_MODEL_NAME,
) -> dict:
    """Return metadata stored with a trained model."""
    return load_model_bundle(model_name)["metadata"]
