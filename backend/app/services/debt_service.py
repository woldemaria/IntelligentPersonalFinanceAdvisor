
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy.orm import Session

from app.models.debt import Debt
from app.schemas.debt import (
    DebtCreate,
    DebtUpdate,
    DebtRepayment,
)


CENT = Decimal("0.01")


def money(value: Decimal) -> Decimal:
    """Round a monetary value to two decimal places."""

    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def create_debt(
    db: Session,
    user_id: int,
    debt_data: DebtCreate,
) -> Debt:
    """Create a debt record for a user."""

    data = debt_data.model_dump()

    principal = data["principal_amount"]

    outstanding = data.get("outstanding_balance")

    if outstanding is None:
        outstanding = principal

    if outstanding < 0 or outstanding > principal:
        raise ValueError(
            "Outstanding balance must be between zero and the principal amount."
        )

    data["outstanding_balance"] = outstanding

    debt = Debt(
        user_id=user_id,
        **data,
        status="paid" if outstanding == 0 else "active",
    )

    try:
        db.add(debt)
        db.commit()
        db.refresh(debt)
        return debt
    except Exception:
        db.rollback()
        raise


def get_debt(
    db: Session,
    user_id: int,
    debt_id: int,
) -> Debt | None:
    """Retrieve one debt belonging to a user."""

    return (
        db.query(Debt)
        .filter(
            Debt.id == debt_id,
            Debt.user_id == user_id,
        )
        .first()
    )


def get_debts(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    active_only: bool = False,
) -> list[Debt]:
    """Retrieve a user's debt records."""

    query = db.query(Debt).filter(
        Debt.user_id == user_id
    )

    if active_only:
        query = query.filter(
            Debt.status == "active"
        )

    return (
        query.order_by(Debt.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_debt(
    db: Session,
    user_id: int,
    debt_id: int,
    debt_data: DebtUpdate,
) -> Debt | None:
    """Update an existing debt record."""

    debt = get_debt(db, user_id, debt_id)

    if debt is None:
        return None

    if debt.status == "paid":
        raise ValueError("A fully paid debt cannot be updated.")

    update_data = debt_data.model_dump(exclude_unset=True)

    new_principal = update_data.get(
        "principal_amount",
        debt.principal_amount,
    )

    new_balance = update_data.get(
        "outstanding_balance",
        debt.outstanding_balance,
    )

    if new_principal <= 0:
        raise ValueError("Principal amount must be greater than zero.")

    if new_balance < 0 or new_balance > new_principal:
        raise ValueError(
            "Outstanding balance must be between zero and the principal amount."
        )

    for field, value in update_data.items():
        setattr(debt, field, value)

    debt.status = "paid" if debt.outstanding_balance == 0 else "active"

    try:
        db.commit()
        db.refresh(debt)
        return debt
    except Exception:
        db.rollback()
        raise


def repay_debt(
    db: Session,
    user_id: int,
    debt_id: int,
    repayment_data: DebtRepayment,
) -> Debt | None:
    """Record a repayment against a user's debt."""

    debt = get_debt(db, user_id, debt_id)

    if debt is None:
        return None

    if debt.status != "active":
        raise ValueError("Only active debts can receive repayments.")

    repayment_amount = repayment_data.amount

    if repayment_amount <= 0:
        raise ValueError("Repayment amount must be greater than zero.")

    if repayment_amount > debt.outstanding_balance:
        raise ValueError(
            "Repayment cannot exceed the outstanding balance."
        )

    debt.outstanding_balance = money(
        debt.outstanding_balance - repayment_amount
    )

    if debt.outstanding_balance == 0:
        debt.status = "paid"

    try:
        db.commit()
        db.refresh(debt)
        return debt
    except Exception:
        db.rollback()
        raise


def delete_debt(
    db: Session,
    user_id: int,
    debt_id: int,
) -> bool:
    """Delete a debt belonging to a user."""

    debt = get_debt(db, user_id, debt_id)

    if debt is None:
        return False

    try:
        db.delete(debt)
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise


def get_debt_progress(
    db: Session,
    user_id: int,
    debt_id: int,
) -> dict | None:
    """Calculate repayment progress for one debt."""

    debt = get_debt(db, user_id, debt_id)

    if debt is None:
        return None

    return {
        "debt_id": debt.id,
        "name": debt.name,
        "principal_amount": debt.principal_amount,
        "outstanding_balance": debt.outstanding_balance,
        "amount_repaid": debt.amount_repaid,
        "repayment_percentage": debt.repayment_percentage,
        "interest_rate": debt.interest_rate,
        "status": debt.status,
        "is_paid": debt.is_paid,
        "currency": debt.currency,
    }


def calculate_simple_interest(
    principal: Decimal,
    annual_rate: Decimal,
    months: int,
) -> Decimal:
    """Estimate simple interest for a specified number of months."""

    if principal < 0:
        raise ValueError("Principal cannot be negative.")

    if annual_rate < 0 or annual_rate > 100:
        raise ValueError("Annual interest rate must be between 0 and 100.")

    if months < 0:
        raise ValueError("Months cannot be negative.")

    interest = (
        principal
        * (annual_rate / Decimal("100"))
        * (Decimal(months) / Decimal("12"))
    )

    return money(interest)


def get_debt_summary(
    db: Session,
    user_id: int,
) -> dict:
    """Calculate overall debt statistics for a user."""

    debts = (
        db.query(Debt)
        .filter(Debt.user_id == user_id)
        .all()
    )

    total_principal = sum(
        (debt.principal_amount for debt in debts),
        Decimal("0.00"),
    )

    total_outstanding = sum(
        (debt.outstanding_balance for debt in debts),
        Decimal("0.00"),
    )

    total_repaid = sum(
        (debt.amount_repaid for debt in debts),
        Decimal("0.00"),
    )

    active_count = sum(
        1 for debt in debts if debt.status == "active"
    )

    paid_count = sum(
        1 for debt in debts if debt.status == "paid"
    )

    return {
        "total_debts": len(debts),
        "active_debts": active_count,
        "paid_debts": paid_count,
        "total_principal": total_principal,
        "total_repaid": total_repaid,
        "total_outstanding": total_outstanding,
        "currency": debts[0].currency if debts else "ETB",
    }
