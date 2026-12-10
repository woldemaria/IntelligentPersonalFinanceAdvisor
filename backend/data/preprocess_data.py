
import logging
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "processed"

TRANSACTIONS_FILE = BASE_DIR / "synthetic_transactions.csv"
USERS_FILE = BASE_DIR / "synthetic_users.csv"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


def normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize column names for consistent processing."""

    df = df.copy()

    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(r"[\s\-]+", "_", regex=True)
    )

    return df


def load_csv(file_path: Path) -> pd.DataFrame:
    """Load a CSV file and normalize its column names."""

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    df = pd.read_csv(file_path)
    df = normalize_column_names(df)

    logger.info(
        "Loaded %s records from %s",
        len(df),
        file_path.name,
    )

    return df


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicate rows."""

    initial_count = len(df)

    df = df.drop_duplicates().copy()

    logger.info(
        "Removed %s duplicate records",
        initial_count - len(df),
    )

    return df


def clean_missing_values(
    df: pd.DataFrame,
    identifier_columns: tuple[str, ...] = (),
) -> pd.DataFrame:
    """
    Remove rows with missing identifiers and handle missing
    numeric and categorical values.
    """

    df = df.copy()

    for column in identifier_columns:
        if column in df.columns:
            df = df.dropna(subset=[column])

    numeric_columns = df.select_dtypes(
        include=["number"]
    ).columns

    categorical_columns = df.select_dtypes(
        include=["object", "category"]
    ).columns

    for column in numeric_columns:
        median_value = df[column].median()

        if pd.notna(median_value):
            df[column] = df[column].fillna(median_value)

    for column in categorical_columns:
        mode_values = df[column].mode(dropna=True)

        if not mode_values.empty:
            df[column] = df[column].fillna(mode_values.iloc[0])

    return df


def clean_transaction_data(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """Clean and validate transaction records."""

    df = normalize_column_names(df)
    df = remove_duplicates(df)

    identifier_columns = tuple(
        column
        for column in ("id", "transaction_id", "user_id")
        if column in df.columns
    )

    df = clean_missing_values(
        df,
        identifier_columns=identifier_columns,
    )

    if "amount" in df.columns:
        df["amount"] = pd.to_numeric(
            df["amount"],
            errors="coerce",
        )

        df = df.dropna(subset=["amount"])
        df = df[df["amount"] >= 0]

    date_columns = [
        column
        for column in ("date", "transaction_date", "created_at")
        if column in df.columns
    ]

    for column in date_columns:
        df[column] = pd.to_datetime(
            df[column],
            errors="coerce",
        )

        df = df.dropna(subset=[column])

    if "type" in df.columns:
        df["type"] = (
            df["type"]
            .astype(str)
            .str.strip()
            .str.lower()
        )

    return df.reset_index(drop=True)


def clean_user_data(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """Clean synthetic user records."""

    df = normalize_column_names(df)
    df = remove_duplicates(df)

    identifier_columns = tuple(
        column
        for column in ("id", "user_id", "email")
        if column in df.columns
    )

    df = clean_missing_values(
        df,
        identifier_columns=identifier_columns,
    )

    if "email" in df.columns:
        df["email"] = (
            df["email"]
            .astype(str)
            .str.strip()
            .str.lower()
        )

    return df.reset_index(drop=True)


def save_processed_data(
    df: pd.DataFrame,
    filename: str,
) -> Path:
    """Save a cleaned dataset into the processed directory."""

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = PROCESSED_DIR / filename

    df.to_csv(
        output_path,
        index=False,
    )

    logger.info(
        "Saved %s cleaned records to %s",
        len(df),
        output_path,
    )

    return output_path


def preprocess_datasets() -> dict[str, int]:
    """Run the complete preprocessing pipeline."""

    transactions = load_csv(TRANSACTIONS_FILE)
    users = load_csv(USERS_FILE)

    transactions = clean_transaction_data(
        transactions
    )

    users = clean_user_data(
        users
    )

    save_processed_data(
        transactions,
        "processed_transactions.csv",
    )

    save_processed_data(
        users,
        "processed_users.csv",
    )

    return {
        "transactions_processed": len(transactions),
        "users_processed": len(users),
    }


if __name__ == "__main__":
    results = preprocess_datasets()

    logger.info(
        "Dataset preprocessing completed: %s",
        results,
    )
