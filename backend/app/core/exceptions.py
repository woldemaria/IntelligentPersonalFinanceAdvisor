
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse


class FinanceAdvisorException(Exception):
    """Base exception for the Finance Advisor application."""

    def __init__(
        self,
        message: str = "An application error occurred.",
        status_code: int = status.HTTP_400_BAD_REQUEST,
        error_code: str = "APPLICATION_ERROR",
    ):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(message)


class AuthenticationException(FinanceAdvisorException):
    """Raised when authentication fails."""

    def __init__(
        self,
        message: str = "Authentication failed.",
    ):
        super().__init__(
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="AUTHENTICATION_ERROR",
        )


class AuthorizationException(FinanceAdvisorException):
    """Raised when a user lacks permission to access a resource."""

    def __init__(
        self,
        message: str = "You are not authorized to perform this action.",
    ):
        super().__init__(
            message=message,
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="AUTHORIZATION_ERROR",
        )


class ResourceNotFoundException(FinanceAdvisorException):
    def __init__(
        self,
        message: str = "The requested resource was not found.",
    ):
        super().__init__(
            message=message,
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="RESOURCE_NOT_FOUND",
        )


class ResourceAlreadyExistsException(FinanceAdvisorException):
    def __init__(
        self,
        message: str = "The resource already exists.",
    ):
        super().__init__(
            message=message,
            status_code=status.HTTP_409_CONFLICT,
            error_code="RESOURCE_ALREADY_EXISTS",
        )


class InsufficientBalanceException(FinanceAdvisorException):
    def __init__(
        self,
        message: str = "Insufficient financial balance.",
    ):
        super().__init__(
            message=message,
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="INSUFFICIENT_BALANCE",
        )


class FinancialValidationException(FinanceAdvisorException):
    def __init__(
        self,
        message: str = "Financial data validation failed.",
    ):
        super().__init__(
            message=message,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_code="FINANCIAL_VALIDATION_ERROR",
        )


class ExternalServiceException(FinanceAdvisorException):
    def __init__(
        self,
        message: str = "An external service is temporarily unavailable.",
    ):
        super().__init__(
            message=message,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            error_code="EXTERNAL_SERVICE_ERROR",
        )


async def finance_advisor_exception_handler(
    request: Request,
    exc: FinanceAdvisorException,
):
    headers = (
        {"WWW-Authenticate": "Bearer"}
        if isinstance(exc, AuthenticationException)
        else None
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": "error",
            "error_code": exc.error_code,
            "message": exc.message,
            "path": request.url.path,
        },
        headers=headers,
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register centralized application exception handlers."""

    app.add_exception_handler(
        FinanceAdvisorException,
        finance_advisor_exception_handler,
    )
