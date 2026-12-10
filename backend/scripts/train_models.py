
import logging

from app.ai.prediction.data_preprocessing import (
    prepare_monthly_expense_dataset,
)
from app.ai.prediction.train_model import (
    train_spending_prediction_model,
)
from app.database.session import SessionLocal
from app.models.user import User


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

logger = logging.getLogger(__name__)


def train_all_user_models() -> dict:
    """
    Train an independent spending prediction model for each user.

    Users without sufficient transaction history are skipped.
    """
    db = SessionLocal()

    results = {
        "trained": [],
        "skipped": [],
        "failed": [],
    }

    try:
        user_ids = [
            user_id
            for (user_id,) in (
                db.query(User.id)
                .order_by(User.id.asc())
                .all()
            )
        ]

        logger.info(
            "Starting prediction model training for %s users.",
            len(user_ids),
        )

        for user_id in user_ids:
            model_name = f"spending_prediction_user_{user_id}"

            try:
                monthly_history = prepare_monthly_expense_dataset(
                    db=db,
                    user_id=user_id,
                    months=24,
                )

                if len(monthly_history) < 8:
                    results["skipped"].append({
                        "user_id": user_id,
                        "reason": (
                            "At least 8 completed monthly records "
                            "are required."
                        ),
                        "available_months": len(monthly_history),
                    })

                    logger.info(
                        "Skipping user %s: insufficient history.",
                        user_id,
                    )
                    continue

                training_result = train_spending_prediction_model(
                    monthly_history=monthly_history,
                    model_name=model_name,
                )

                results["trained"].append({
                    "user_id": user_id,
                    "model_name": model_name,
                    "evaluation": training_result["evaluation"],
                    "sample_count": training_result["sample_count"],
                })

                logger.info(
                    "Successfully trained model for user %s.",
                    user_id,
                )

            except ValueError as exc:
                results["skipped"].append({
                    "user_id": user_id,
                    "reason": str(exc),
                })

                logger.warning(
                    "Skipping user %s: %s",
                    user_id,
                    exc,
                )

            except Exception:
                logger.exception(
                    "Failed to train model for user %s.",
                    user_id,
                )

                results["failed"].append({
                    "user_id": user_id,
                    "reason": "Unexpected training error. Check application logs.",
                })

        logger.info(
            "Training completed. Trained: %s, skipped: %s, failed: %s.",
            len(results["trained"]),
            len(results["skipped"]),
            len(results["failed"]),
        )

        return results

    finally:
        db.close()


if __name__ == "__main__":
    summary = train_all_user_models()

    print("\n========== MODEL TRAINING SUMMARY ==========")
    print(f"Trained: {len(summary['trained'])}")
    print(f"Skipped: {len(summary['skipped'])}")
    print(f"Failed: {len(summary['failed'])}")
