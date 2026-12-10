
import logging
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.permissions import get_current_active_user
from app.database.session import get_db
from app.schemas.financial_dashboard import FinancialDashboardResponse
from app.services.financial_dashboard_service import (
    get_financial_dashboard,
)


logger = logging.getLogger(__name__)

router = APIRouter()


@router.get(
    "/",
    response_model=FinancialDashboardResponse,
    status_code=status.HTTP_200_OK,
    summary="Get financial dashboard",
    description=(
        "Retrieve the authenticated user's financial dashboard, "
        "including monthly financial metrics, budgets, savings, "
        "debts, transactions, and financial health."
    ),
)
def get_dashboard(
    reporting_date: date | None = Query(
        default=None,
        description="Reporting date in YYYY-MM-DD format.",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user),
):
    try:
        return get_financial_dashboard(
            db=db,
            user_id=current_user.id,
            reporting_date=reporting_date,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        logger.exception(
            "Failed to generate financial dashboard for user %s",
            current_user.id,
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to generate financial dashboard.",
        ) from exc
