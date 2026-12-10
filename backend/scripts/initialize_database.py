
import logging

from app.database.base import Base
from app.database.connection import engine
from app.database.session import SessionLocal

# Import all models so SQLAlchemy registers their tables.
from app.models import (
    User,
    FinancialRecommendationHistory,
    Category,
    Transaction,
    Budget,
    SavingsGoal,
    Debt,
    FinancialProfile,
    Notification,
    ChatHistory,
    ChatbotMemory,
    RecurringTransaction,
)

from app.services.category_service import (
    initialize_default_categories,
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


def initialize_database():
    """Create database tables and initialize default categories."""

    db = SessionLocal()

    try:
        logger.info("Creating database tables...")

        Base.metadata.create_all(bind=engine)

        logger.info("Database tables created successfully.")

        logger.info("Initializing default financial categories...")

        created_count = initialize_default_categories(db)

        logger.info(
            "Default category initialization completed. "
            "%s new categories created.",
            created_count,
        )

        total_categories = db.query(Category).count()

        logger.info(
            "Total categories currently in database: %s",
            total_categories,
        )

        logger.info("Database initialization completed successfully.")

    except Exception:
        db.rollback()
        logger.exception("Database initialization failed.")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    initialize_database()

