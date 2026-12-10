from sqlalchemy.orm import Session

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)
from app.models.user import User
from app.schemas.user import UserCreate


def register_user(
    db: Session,
    user_data: UserCreate,
) -> User:
    """Create and persist a new user account."""

    email = str(user_data.email).strip().lower()

    existing_user = (
        db.query(User)
        .filter(User.email == email)
        .first()
    )

    if existing_user is not None:
        raise ValueError("An account with this email already exists.")

    new_user = User(
        full_name=user_data.full_name.strip(),
        email=email,
        hashed_password=hash_password(user_data.password),
        is_active=True,
        is_verified=False,
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


def authenticate_user(
    db: Session,
    email: str,
    password: str,
) -> User | None:
    """Verify credentials and return the user when valid."""

    normalized_email = email.strip().lower()

    user = (
        db.query(User)
        .filter(User.email == normalized_email)
        .first()
    )

    if user is None:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    if not user.is_active:
        return None

    return user


def create_user_access_token(
    user: User,
) -> str:
    """Issue a JWT access token for the given user."""

    return create_access_token(subject=user.id)


def change_user_password(
    db: Session,
    user: User,
    current_password: str,
    new_password: str,
) -> User:
    """Change a user's password after verifying the current one."""

    if not verify_password(current_password, user.hashed_password):
        raise ValueError("The current password is incorrect.")

    user.hashed_password = hash_password(new_password)

    db.add(user)
    db.commit()
    db.refresh(user)

    return user
