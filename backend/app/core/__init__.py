
from app.core.config import settings

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)

_PERMISSION_NAMES = {
    "get_current_user",
    "get_current_active_user",
    "verify_resource_ownership",
    "get_owned_resource",
    "CurrentUser",
    "DatabaseSession",
}


def __getattr__(name):
    if name in _PERMISSION_NAMES:
        from app.core import permissions as _permissions

        return getattr(_permissions, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

from app.core.exceptions import (
    FinanceAdvisorException,
    AuthenticationException,
    AuthorizationException,
    ResourceNotFoundException,
    ResourceAlreadyExistsException,
    InsufficientBalanceException,
    FinancialValidationException,
    ExternalServiceException,
    register_exception_handlers,
)

__all__ = [
    "settings",
    "hash_password",
    "verify_password",
    "create_access_token",
    "decode_access_token",
    "get_current_user",
    "get_current_active_user",
    "verify_resource_ownership",
    "get_owned_resource",
    "CurrentUser",
    "DatabaseSession",
    "FinanceAdvisorException",
    "AuthenticationException",
    "AuthorizationException",
    "ResourceNotFoundException",
    "ResourceAlreadyExistsException",
    "InsufficientBalanceException",
    "FinancialValidationException",
    "ExternalServiceException",
    "register_exception_handlers",
]

