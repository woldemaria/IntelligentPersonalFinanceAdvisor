
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Literal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


if TYPE_CHECKING:
    from app.models.user import User
    from app.models.transaction import Transaction
    from app.models.budget import Budget


CategoryType = Literal["income", "expense"]


def utc_now() -> datetime:
    """Return the current UTC date and time."""
    return datetime.now(timezone.utc)


class Category(Base):
    """
    Represents a financial category.

    Categories classify income and expense transactions.

    A category can either be:
    - A shared system category with no user_id.
    - A custom category owned by a specific user.
    """

    __tablename__ = "categories"

    __table_args__ = (
        CheckConstraint(
            "category_type IN ('income', 'expense')",
            name="valid_category_type",
        ),
        CheckConstraint(
            "length(trim(name)) BETWEEN 2 AND 100",
            name="valid_category_name",
        ),
        CheckConstraint(
            "user_id IS NOT NULL OR is_default = 1",
            name="default_category_must_be_shared",
        ),
        UniqueConstraint(
            "user_id",
            "name",
            "category_type",
            name="uq_categories_user_name_type",
        ),
        Index(
            "ix_categories_user_type",
            "user_id",
            "category_type",
        ),
        Index(
            "ix_categories_is_default",
            "is_default",
        ),
    )

    # Primary key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
    )

    # Category information
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    category_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    # Default/shared or custom category
    is_default: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="0",
    )

    # NULL means this category is shared by all users.
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey(
            "users.id",
            ondelete="CASCADE",
        ),
        nullable=True,
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
        server_default=func.current_timestamp(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
        onupdate=utc_now,
        server_default=func.current_timestamp(),
    )

    # Relationships
    user: Mapped["User | None"] = relationship(
        back_populates="categories",
    )

    transactions: Mapped[list["Transaction"]] = relationship(
        back_populates="category",
        passive_deletes=True,
    )

    budgets: Mapped[list["Budget"]] = relationship(
        back_populates="category",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return (
            f"Category(id={self.id!r}, "
            f"name={self.name!r}, "
            f"category_type={self.category_type!r}, "
            f"user_id={self.user_id!r})"
        )
