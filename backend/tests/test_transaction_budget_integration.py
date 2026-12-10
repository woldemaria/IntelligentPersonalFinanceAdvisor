
from datetime import date, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.models import User, Category, Budget, Transaction
from app.schemas.transaction import TransactionCreate, TransactionUpdate
from app.services.transaction_service import (
    create_transaction,
    update_transaction,
    delete_transaction,
)


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )

    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()

    try:
        user = User(
            full_name="Test User",
            email="budget-test@example.com",
            hashed_password="test-password-hash-xxxxxxxxxxxxxxxxxxxxxxxxxxxx",
        )
        session.add(user)
        session.flush()

        category = Category(
            name="Test Food",
            category_type="expense",
            description="Test expense category",
            is_default=False,
            user_id=user.id,
        )
        session.add(category)
        session.flush()

        budget = Budget(
            user_id=user.id,
            category_id=category.id,
            name="Food Budget",
            amount=Decimal("5000.00"),
            spent_amount=Decimal("0.00"),
            period="monthly",
            start_date=date.today() - timedelta(days=5),
            end_date=date.today() + timedelta(days=25),
        )
        session.add(budget)
        session.commit()

        yield session, user.id, category.id, budget.id

    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_create_expense_updates_budget(db):
    session, user_id, category_id, budget_id = db

    transaction = create_transaction(
        session,
        user_id,
        TransactionCreate(
            title="Groceries",
            amount=Decimal("500.00"),
            transaction_type="expense",
            category_id=category_id,
            transaction_date=date.today(),
        ),
    )

    budget = session.get(Budget, budget_id)

    assert transaction.id is not None
    assert budget.spent_amount == Decimal("500.00")


def test_update_expense_adjusts_budget(db):
    session, user_id, category_id, budget_id = db

    transaction = create_transaction(
        session,
        user_id,
        TransactionCreate(
            title="Groceries",
            amount=Decimal("500.00"),
            transaction_type="expense",
            category_id=category_id,
            transaction_date=date.today(),
        ),
    )

    updated = update_transaction(
        session,
        user_id,
        transaction.id,
        TransactionUpdate(amount=Decimal("800.00")),
    )

    budget = session.get(Budget, budget_id)

    assert updated.amount == Decimal("800.00")
    assert budget.spent_amount == Decimal("800.00")


def test_delete_expense_reverses_budget(db):
    session, user_id, category_id, budget_id = db

    transaction = create_transaction(
        session,
        user_id,
        TransactionCreate(
            title="Groceries",
            amount=Decimal("500.00"),
            transaction_type="expense",
            category_id=category_id,
            transaction_date=date.today(),
        ),
    )

    result = delete_transaction(
        session,
        user_id,
        transaction.id,
    )

    budget = session.get(Budget, budget_id)

    assert result is True
    assert budget.spent_amount == Decimal("0.00")
