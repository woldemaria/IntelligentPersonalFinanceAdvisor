
import logging
import re
from pathlib import Path
from typing import Any

import pandas as pd

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "processed"

TRANSACTIONS_FILE = PROCESSED_DIR / "processed_transactions.csv"
USERS_FILE = PROCESSED_DIR / "processed_users.csv"

EMAIL_PATTERN = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@"
    r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)+$"
)


def load_processed_dataset(file_path: Path) -> pd.DataFrame:
    """Load a processed dataset."""

    if not file_path.exists():
        raise FileNotFoundError(
            f"Processed dataset not found: {file_path}"
        )

    return pd.read_csv(file_path)


def find_column(
    df: pd.DataFrame,
    candidates: tuple[str, ...],
) -> str | None:
    """Find the first available column from a list of candidates."""

    return next(
        (column for column in candidates if column in df.columns),
        None,
    )


def validate_required_columns(
    df: pd.DataFrame,
    required_columns: tuple[str, ...],
    dataset_name: str,
) -> list[str]:
    """Identify missing required columns."""

    return [
        f"{dataset_name}: missing required column '{column}'"
        for column in required_columns
        if column not in df.columns
    ]


def validate_unique_identifier(
    df: pd.DataFrame,
    identifier_column: str | None,
    dataset_name: str,
) -> list[str]:
    """Check identifier completeness and uniqueness."""

    if identifier_column is None:
        return [
            f"{dataset_name}: no recognized identifier column found"
        ]

    errors = []

    if df[identifier_column].isna().any():
        errors.append(
            f"{dataset_name}: '{identifier_column}' contains missing values"
        )

    if df[identifier_column].duplicated().any():
        duplicate_count = int(
            df[identifier_column].duplicated().sum()
        )

        errors.append(
            f"{dataset_name}: '{identifier_column}' contains "
            f"{duplicate_count} duplicate values"
        )

    return errors


def validate_transaction_amounts(
    transactions: pd.DataFrame,
) -> list[str]:
    """Check transaction amount values."""

    amount_column = find_column(
        transactions,
        ("amount", "transaction_amount"),
    )

    if amount_column is None:
        return [
            "Transactions: no recognized amount column found"
        ]

    amounts = pd.to_numeric(
        transactions[amount_column],
        errors="coerce",
    )

    errors = []

    if amounts.isna().any():
        errors.append(
            "Transactions: amount column contains missing or nonnumeric values"
        )

    if (amounts.dropna() < 0).any():
        errors.append(
            "Transactions: amount column contains negative values"
        )

    return errors


def validate_transaction_dates(
    transactions: pd.DataFrame,
) -> list[str]:
    """Check transaction date values."""

    date_column = find_column(
        transactions,
        ("date", "transaction_date", "created_at"),
    )

    if date_column is None:
        return [
            "Transactions: no recognized transaction date column found"
        ]

    dates = pd.to_datetime(
        transactions[date_column],
        errors="coerce",
    )

    if dates.isna().any():
        return [
            "Transactions: date column contains invalid or missing dates"
        ]

    return []


def validate_transaction_users(
    transactions: pd.DataFrame,
    users: pd.DataFrame,
) -> list[str]:
    """Check that every transaction references an existing user."""

    transaction_user_column = find_column(
        transactions,
        ("user_id",),
    )

    user_identifier_column = find_column(
        users,
        ("id", "user_id"),
    )

    if (
        transaction_user_column is None
        or user_identifier_column is None
    ):
        return [
            "Relationship validation skipped: user identifier columns "
            "could not be identified"
        ]

    transaction_user_ids = set(
        transactions[transaction_user_column].dropna().astype(str)
    )

    valid_user_ids = set(
        users[user_identifier_column].dropna().astype(str)
    )

    unknown_user_ids = transaction_user_ids - valid_user_ids

    if unknown_user_ids:
        return [
            "Transactions: "
            f"{len(unknown_user_ids)} user identifiers do not exist "
            "in the users dataset"
        ]

    return []


def validate_user_emails(
    users: pd.DataFrame,
) -> list[str]:
    """Validate email values when the dataset contains an email column."""

    if "email" not in users.columns:
        return []

    errors = []

    emails = users["email"].dropna().astype(str).str.strip()

    invalid_emails = emails[
        ~emails.str.match(EMAIL_PATTERN)
    ]

    if not invalid_emails.empty:
        errors.append(
            f"Users: {len(invalid_emails)} invalid email addresses found"
        )

    return errors


def validate_datasets() -> dict[str, Any]:
    """Run all dataset validation checks."""

    transactions = load_processed_dataset(
        TRANSACTIONS_FILE
    )

    users = load_processed_dataset(
        USERS_FILE
    )

    errors = []

    errors.extend(
        validate_required_columns(
            transactions,
            ("user_id", "amount"),
            "Transactions",
        )
    )

    errors.extend(
        validate_required_columns(
            users,
            (),
            "Users",
        )
    )

    transaction_id_column = find_column(
        transactions,
        ("id", "transaction_id"),
    )

    user_id_column = find_column(
        users,
        ("id", "user_id"),
    )

    errors.extend(
        validate_unique_identifier(
            transactions,
            transaction_id_column,
            "Transactions",
        )
    )

    errors.extend(
        validate_unique_identifier(
            users,
            user_id_column,
            "Users",
        )
    )

    errors.extend(
        validate_transaction_amounts(transactions)
    )

    errors.extend(
        validate_transaction_dates(transactions)
    )

    errors.extend(
        validate_transaction_users(transactions, users)
    )

    errors.extend(
        validate_user_emails(users)
    )

    result = {
        "valid": len(errors) == 0,
        "transaction_count": len(transactions),
        "user_count": len(users),
        "error_count": len(errors),
        "errors": errors,
    }

    return result


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    validation_result = validate_datasets()

    logger.info(
        "Dataset validation result: %s",
        validation_result,
    )

    if not validation_result["valid"]:
        raise SystemExit(1)
