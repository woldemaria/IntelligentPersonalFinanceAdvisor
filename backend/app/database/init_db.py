import logging

from sqlalchemy import inspect
from sqlalchemy.orm import configure_mappers

from app.database.base import Base
from app.database.connection import engine
import app.models  # Register every SQLAlchemy model.

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def initialize_database() -> None:
    """Create missing database tables without deleting existing data."""

    configure_mappers()

    logger.info("Registered models: %s", len(Base.metadata.tables))

    if not Base.metadata.tables:
        raise RuntimeError("No SQLAlchemy models were registered.")

    Base.metadata.create_all(bind=engine)

    inspector = inspect(engine)
    tables = sorted(inspector.get_table_names())

    logger.info("Database initialization completed.")
    logger.info("Created/available tables (%s):", len(tables))

    for table in tables:
        logger.info("  - %s", table)

    missing_tables = set(Base.metadata.tables) - set(tables)

    if missing_tables:
        raise RuntimeError(
            f"Some tables were not created: {sorted(missing_tables)}"
        )


if __name__ == "__main__":
    initialize_database()
    Base.metadata.create_all(bind=engine)

    inspector = inspect(engine)
    tables = sorted(inspector.get_table_names())

    logger.info("Database initialization completed.")
    logger.info("Available tables: %s", len(tables))

    for table in tables:
        logger.info("  - %s", table)

    missing = set(Base.metadata.tables) - set(tables)

    if missing:
        raise RuntimeError(f"Missing tables: {sorted(missing)}")


if __name__ == "__main__":
    initialize_database()
