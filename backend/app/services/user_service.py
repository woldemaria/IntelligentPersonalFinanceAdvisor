
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserUpdate
from app.core.security import hash_password


def get_user_by_id(
    db: Session,
    user_id: int,
) -> User | None:
    """Retrieve a user by their ID."""

    return (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )


def get_user_by_email(
    db: Session,
    email: str,
) -> User | None:
    """Retrieve a user by email address."""

    normalized_email = email.strip().lower()

    return (
        db.query(User)
        .filter(User.email == normalized_email)
        .first()
    )


def get_all_users(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    active_only: bool = False,
) -> list[User]:
    """Retrieve users with pagination."""

    query = db.query(User)

    if active_only:
        query = query.filter(User.is_active.is_(True))

    return (
        query.order_by(User.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_user(
    db: Session,
    user_id: int,
    user_data: UserUpdate,
) -> User | None:
    """Update a user's account information."""

    user = get_user_by_id(db, user_id)

    if user is None:
        return None

    update_data = user_data.model_dump(exclude_unset=True)

    if "email" in update_data:
        if update_data["email"] is not None:
            normalized_email = update_data["email"].strip().lower()

            existing_user = get_user_by_email(
                db,
                normalized_email,
            )

            if existing_user and existing_user.id != user_id:
                raise ValueError(
                    "This email address is already registered."
                )

            update_data["email"] = normalized_email

    # Never allow account update requests to modify protected fields.
    protected_fields = {
        "id",
        "hashed_password",
        "is_active",
        "is_verified",
        "created_at",
        "updated_at",
    }

    for field in protected_fields:
        update_data.pop(field, None)

    for field, value in update_data.items():
        if value is not None:
            setattr(user, field, value)

    try:
        db.commit()
        db.refresh(user)
        return user

    except Exception:
        db.rollback()
        raise


def change_user_password(
    db: Session,
    user_id: int,
    new_password: str,
) -> User | None:
    """Change a user's password securely."""

    user = get_user_by_id(db, user_id)

    if user is None:
        return None

    if len(new_password) < 8:
        raise ValueError(
            "Password must contain at least 8 characters."
        )

    user.hashed_password = hash_password(new_password)

    try:
        db.commit()
        db.refresh(user)
        return user

    except Exception:
        db.rollback()
        raise


def deactivate_user(
    db: Session,
    user_id: int,
) -> User | None:
    """Deactivate a user account without deleting financial records."""

    user = get_user_by_id(db, user_id)

    if user is None:
        return None

    user.is_active = False

    try:
        db.commit()
        db.refresh(user)
        return user

    except Exception:
        db.rollback()
        raise


def activate_user(
    db: Session,
    user_id: int,
) -> User | None:
    """Reactivate a user account."""

    user = get_user_by_id(db, user_id)

    if user is None:
        return None

    user.is_active = True

    try:
        db.commit()
        db.refresh(user)
        return user

    except Exception:
        db.rollback()
        raise


def delete_user(
    db: Session,
    user_id: int,
) -> bool:
    """Permanently delete a user and associated records."""

    user = get_user_by_id(db, user_id)

    if user is None:
        return False

    try:
        db.delete(user)
        db.commit()
        return True

    except Exception:
        db.rollback()
        raise


def count_users(
    db: Session,
    active_only: bool = False,
) -> int:
    """Count registered users."""

    query = db.query(User)

    if active_only:
        query = query.filter(User.is_active.is_(True))

    return query.count()
