from decimal import Decimal
from sqlalchemy.orm import Session

from app.models.transaction import Transaction


def detect_spending_anomalies(
    db: Session,
    user_id: int,
    threshold_multiplier: Decimal = Decimal("2.0"),
) -> list[dict]:
    """Detect transactions whose amount exceeds a multiple of the user's average."""

    transactions = (
        db.query(Transaction)
        .filter(
            Transaction.user_id == user_id,
            Transaction.transaction_type == "expense",
        )
        .all()
    )

    if not transactions:
        return []

    average = sum(
        (Decimal(str(t.amount)) for t in transactions),
        Decimal("0.00"),
    ) / Decimal(len(transactions))

    threshold = average * threshold_multiplier

    anomalies = []

    for transaction in transactions:
        amount = Decimal(str(transaction.amount))
        if amount >= threshold:
            anomalies.append(
                {
                    "transaction_id": transaction.id,
                    "amount": amount,
                    "average_amount": average,
                    "threshold": threshold,
                    "reason": "Amount exceeds anomaly threshold.",
                }
            )

    return anomalies
