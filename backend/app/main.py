from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.api.v1.router import api_router
from app.services.recurring_transaction_scheduler import (
    start_recurring_transaction_scheduler,
    stop_recurring_transaction_scheduler,
)


logger = logging.getLogger(__name__)

# Validate security settings before starting the API.
settings.validate_production_security()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application startup and shutdown resources.
    """

    logger.info("Starting Intelligent Finance Advisor API...")

    start_recurring_transaction_scheduler()

    try:
        yield
    finally:
        logger.info("Shutting down Intelligent Finance Advisor API...")

        stop_recurring_transaction_scheduler()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "Intelligent Personal Finance Advisor: "
        "an AI-powered financial management system "
        "with NLP chatbot, spending prediction, "
        "financial health analysis, and budget optimization."
    ),
    debug=settings.DEBUG,
    lifespan=lifespan,
)


# Register centralized exception handlers.
register_exception_handlers(app)


# Configure frontend communication.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routes.
app.include_router(
    api_router,
    prefix="/api/v1",
)


@app.get("/", tags=["System"])
def root():
    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "documentation": "/docs",
    }


@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "healthy",
        "message": "Intelligent Personal Finance Advisor API is running.",
    }
