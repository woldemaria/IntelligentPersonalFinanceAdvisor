
from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import (
    AuthenticationException,
    AuthorizationException,
    ResourceNotFoundException,
)
from app.core.security import decode_access_token
from app.database.session import get_db
from app.models.user import User


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/login",
    auto_error=False,
)


def get_current_user(
    token: Annotated[str | None, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    """Authenticate the request and retrieve its user."""

    if not token:
        raise AuthenticationException(
            message="You must log in to access this resource."
        )

    payload = decode_access_token(token)

    if payload is None:
        raise AuthenticationException(
            message="The authentication token is invalid or expired."
        )

    subject = payload.get("sub")

    try:
        user_id = int(subject)
    except (TypeError, ValueError) as exc:
        raise AuthenticationException(
            message="The authentication token contains an invalid user ID."
        ) from exc

    if user_id <= 0:
        raise AuthenticationException(
            message="The authentication token contains an invalid user ID."
        )

    user = db.scalar(
        select(User).where(User.id == user_id)
    )

    if user is None:
        raise AuthenticationException(
            message="The authenticated user no longer exists."
        )

    if not user.is_active:
        raise AuthorizationException(
            message="Your account is inactive. Contact support."
        )

    return user


def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    """Require an active user account."""

    if not current_user.is_active:
        raise AuthorizationException(
            message="Your account is inactive."
        )

    return current_user


def verify_resource_ownership(
    resource_user_id: int,
    current_user: User,
) -> None:
    """Verify that a resource belongs to the authenticated user."""

    if resource_user_id != current_user.id:
        raise AuthorizationException(
            message="You are not authorized to access this resource."
        )


def get_owned_resource(
    resource,
    current_user: User,
    resource_name: str = "Resource",
):
    """Verify that a resource exists and belongs to the current user."""

    if resource is None:
        raise ResourceNotFoundException(
            message=f"{resource_name} was not found."
        )

    resource_user_id = getattr(resource, "user_id", None)

    if resource_user_id != current_user.id:
        raise AuthorizationException(
            message="You are not authorized to access this resource."
        )

    return resource


CurrentUser = Annotated[
    User,
    Depends(get_current_active_user),
]

DatabaseSession = Annotated[
    Session,
    Depends(get_db),
]

