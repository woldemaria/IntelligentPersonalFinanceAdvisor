from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.budget import Budget
from app.models.category import Category
from app.schemas.transaction import TransactionCreate, TransactionUpdate


ZERO = Decimal("0.00")


def validate_category(
    db: Session,
    category_id: int | None,
    transaction_type: str,
) -> None:
    """Validate that a category exists and matches the transaction type."""

    if category_id is None:
        return

    category = (
        db.query(Category)
        .filter(Category.id == category_id)
        .first()
    )

    if category is None:
        raise ValueError("The selected category does not exist.")

    if category.category_type != transaction_type:
        raise ValueError(
            "The selected category does not match the transaction type."
        )


def _adjust_matching_budgets(
    db: Session,
    user_id: int,
    category_id: int | None,
    transaction_date: date,
    amount_difference: Decimal,
) -> None:
    """Adjust matching active budgets for an expense change."""

    budgets = (
        db.query(Budget)
        .filter(
            Budget.user_id == user_id,
            Budget.is_active.is_(True),
            Budget.start_date <= transaction_date,
            Budget.end_date >= transaction_date,
        )
        .all()
    )

    for budget in budgets:
        if (
            budget.category_id is not None
            and budget.category_id != category_id
        ):
            continue

        current_amount = Decimal(str(budget.spent_amount or ZERO))

        budget.spent_amount = max(
            ZERO,
            current_amount + amount_difference,
        )



def _update_matching_budgets(
    db: Session,
    user_id: int,
    category_id: int | None,
    transaction_date: date,
    amount: Decimal,
) -> None:
    """Update matching budgets when a recurring expense is created."""

    _adjust_matching_budgets(
        db=db,
        user_id=user_id,
        category_id=category_id,
        transaction_date=transaction_date,
        amount_difference=amount,
    )


def create_transaction(
    db: Session,
    user_id: int,
    transaction_data: TransactionCreate,
) -> Transaction:
    """Create a transaction and update matching expense budgets."""

    try:
        data = transaction_data.model_dump()

        validate_category(
            db=db,
            category_id=data.get("category_id"),
            transaction_type=data["transaction_type"],
        )

        transaction = Transaction(
            user_id=user_id,
            **data,
        )

        db.add(transaction)
        db.flush()

        if transaction.transaction_type == "expense":
            _adjust_matching_budgets(
                db=db,
                user_id=user_id,
                category_id=transaction.category_id,
                transaction_date=transaction.transaction_date,
                amount_difference=Decimal(str(transaction.amount)),
            )

        db.commit()
        db.refresh(transaction)

        return transaction

    except Exception:
        db.rollback()
        raise


def get_transaction(
    db: Session,
    user_id: int,
    transaction_id: int,
) -> Transaction | None:
    """Retrieve a transaction belonging to the current user."""

    return (
        db.query(Transaction)
        .filter(
            Transaction.id == transaction_id,
            Transaction.user_id == user_id,
        )
        .first()
    )


def get_transactions(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    transaction_type: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
) -> list[Transaction]:
    """Retrieve transactions with optional filters."""

    query = db.query(Transaction).filter(
        Transaction.user_id == user_id
    )

    if transaction_type is not None:
        query = query.filter(
            Transaction.transaction_type == transaction_type
        )

    if start_date is not None:
        query = query.filter(
            Transaction.transaction_date >= start_date
        )

    if end_date is not None:
        query = query.filter(
            Transaction.transaction_date <= end_date
        )

    return (
        query.order_by(
            Transaction.transaction_date.desc(),
            Transaction.id.desc(),
        )
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_transaction(
    db: Session,
    user_id: int,
    transaction_id: int,
    transaction_data: TransactionUpdate,
) -> Transaction | None:
    """Update a transaction and correctly adjust affected budgets."""

    try:
        transaction = get_transaction(
            db=db,
            user_id=user_id,
            transaction_id=transaction_id,
        )

        if transaction is None:
            return None

        old_type = transaction.transaction_type
        old_category_id = transaction.category_id
        old_date = transaction.transaction_date
        old_amount = Decimal(str(transaction.amount))

        update_data = transaction_data.model_dump(
            exclude_unset=True
        )

        new_type = update_data.get(
            "transaction_type",
            old_type,
        )

        new_category_id = update_data.get(
            "category_id",
            old_category_id,
        )

        new_date = update_data.get(
            "transaction_date",
            old_date,
        )

        new_amount = Decimal(
            str(update_data.get("amount", old_amount))
        )

        if (
            "category_id" in update_data
            or "transaction_type" in update_data
        ):
            validate_category(
                db=db,
                category_id=new_category_id,
                transaction_type=new_type,
            )

        # Reverse the old expense budget impact.
        if old_type == "expense":
            _adjust_matching_budgets(
                db=db,
                user_id=user_id,
                category_id=old_category_id,
                transaction_date=old_date,
                amount_difference=-old_amount,
            )

        # Apply transaction changes.
        for field, value in update_data.items():
            setattr(transaction, field, value)

        # Apply the new expense budget impact.
        if new_type == "expense":
            _adjust_matching_budgets(
                db=db,
                user_id=user_id,
                category_id=new_category_id,
                transaction_date=new_date,
                amount_difference=new_amount,
            )

        db.commit()
        db.refresh(transaction)

        return transaction

    except Exception:
        db.rollback()
        raise


def delete_transaction(
    db: Session,
    user_id: int,
    transaction_id: int,
) -> bool:
    """Delete a transaction and reverse its budget impact."""

    try:
        transaction = get_transaction(
            db=db,
            user_id=user_id,
            transaction_id=transaction_id,
        )

        if transaction is None:
            return False

        if transaction.transaction_type == "expense":
            _adjust_matching_budgets(
                db=db,
                user_id=user_id,
                category_id=transaction.category_id,
                transaction_date=transaction.transaction_date,
                amount_difference=-Decimal(
                    str(transaction.amount)
                ),
            )

        db.delete(transaction)
        db.commit()

        return True

    except Exception:
        db.rollback()
        raise


def calculate_transaction_totals(
    db: Session,
    user_id: int,
    start_date: date | None = None,
    end_date: date | None = None,
) -> dict:
    """Calculate income, expenses, balance, and count."""

    query = db.query(Transaction).filter(
        Transaction.user_id == user_id
    )

    if start_date is not None:
        query = query.filter(
            Transaction.transaction_date >= start_date
        )

    if end_date is not None:
        query = query.filter(
            Transaction.transaction_date <= end_date
        )

    transactions = query.all()

    total_income = sum(
        (
            Decimal(str(transaction.amount))
            for transaction in transactions
            if transaction.transaction_type == "income"
        ),
        ZERO,
    )

    total_expenses = sum(
        (
            Decimal(str(transaction.amount))
            for transaction in transactions
            if transaction.transaction_type == "expense"
        ),
        ZERO,
    )

    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "net_balance": total_income - total_expenses,
        "transaction_count": len(transactions),
        "currency": "ETB",
    }
