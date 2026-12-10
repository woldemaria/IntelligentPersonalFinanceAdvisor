import logging
from datetime import datetime, timezone

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.services.recurring_transaction_processor import (
    process_due_recurring_transactions,
)


logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler(
    timezone=timezone.utc,
)

JOB_ID = "process_due_recurring_transactions"


def run_recurring_transaction_job() -> dict:
    """
    Execute the recurring transaction processor using
    an independent database session.
    """

    db: Session = SessionLocal()

    try:
        logger.info(
            "Starting recurring transaction processing at %s",
            datetime.now(timezone.utc).isoformat(),
        )

        result = process_due_recurring_transactions(db=db)

        logger.info(
            "Recurring transaction processing completed: "
            "total_due=%s, successful=%s, failed=%s",
            result["total_due"],
            result["successful"],
            result["failed"],
        )

        for item in result["results"]:
            if not item["success"]:
                logger.warning(
                    "Recurring transaction %s was not processed: %s",
                    item["recurring_transaction_id"],
                    item["message"],
                )

        return result

    except Exception:
        db.rollback()
        logger.exception(
            "Unexpected error during recurring transaction processing."
        )
        raise

    finally:
        db.close()


def start_recurring_transaction_scheduler() -> None:
    """
    Start the recurring transaction background scheduler.

    The job runs every five minutes. Existing jobs are replaced
    safely if the scheduler is started more than once in this process.
    """

    if scheduler.running:
        logger.info(
            "Recurring transaction scheduler is already running."
        )
        return

    scheduler.add_job(
        func=run_recurring_transaction_job,
        trigger=IntervalTrigger(minutes=5, timezone=timezone.utc),
        id=JOB_ID,
        name="Process due recurring transactions",
        replace_existing=True,
        coalesce=True,
        max_instances=1,
        misfire_grace_time=300,
    )

    scheduler.start()

    logger.info(
        "Recurring transaction scheduler started. "
        "Processing interval: every 5 minutes."
    )


def stop_recurring_transaction_scheduler() -> None:
    """
    Stop the scheduler gracefully during application shutdown.
    """

    if not scheduler.running:
        logger.info(
            "Recurring transaction scheduler is not running."
        )
        return

    scheduler.shutdown(wait=True)

    logger.info(
        "Recurring transaction scheduler stopped."
    )
