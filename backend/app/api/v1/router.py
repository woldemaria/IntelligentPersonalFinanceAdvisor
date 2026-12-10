from app.api.v1.endpoints import predictions
from app.api.v1.endpoints import recurring_reports
from app.api.v1.endpoints import recurring_transactions
from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth,
    chatbot,
    financial_dashboard,
    financial_recommendations,

    transactions,
    recurring_transaction_calendar,
    budgets,
    savings_goals,
    debts,
   financial_recommendation_history,
    financial_health,
    categories,
    notifications,
    optimization,
    reports,
)

api_router = APIRouter()

api_router.include_router(
    chatbot.router,
    prefix="/chatbot",
    tags=["AI Financial Advisor"],
)



api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"],
)
api_router.include_router(
    predictions.router,
    prefix="/predictions",
    tags=["Financial Predictions"],
)
api_router.include_router(
    recurring_reports.router,
    prefix="/recurring-reports",
    tags=["Recurring Financial Reports"],
)
api_router.include_router(
    recurring_transactions.router,
    prefix="/recurring-transactions",
    tags=["Recurring Transactions"],
)

api_router.include_router(
    transactions.router,
    prefix="/transactions",
    tags=["Transactions"],
)

api_router.include_router(
    reports.router,
    prefix="/reports",
    tags=["Financial Reports"],
)
api_router.include_router(
    financial_recommendations.router,
    prefix="/financial-recommendations",
    tags=["Financial Recommendations"],
)  
api_router.include_router(
    notifications.router,
    prefix="/notifications",
    tags=["Notifications"],
)
api_router.include_router(
    budgets.router,
    prefix="/budgets",
    tags=["Budgets"],
)

api_router.include_router(
    optimization.router,
    prefix="/optimization",
    tags=["Budget Optimization"],
)

api_router.include_router(
    savings_goals.router,
    prefix="/savings-goals",
    tags=["Savings Goals"],
)

 
api_router.include_router(
    financial_recommendation_history.router,
    prefix="/financial-recommendation-history",
    tags=["Financial Recommendation History"],
)
# Recurring transaction calendar
api_router.include_router(
    recurring_transaction_calendar.router,
    prefix="/recurring-calendar",
    tags=["Recurring Transaction Calendar"],
)
api_router.include_router(
    debts.router,
    prefix="/debts",
    tags=["Debt Management"],
)

api_router.include_router(
    financial_health.router,
    prefix="/financial-health",
    tags=["Financial Health"],
)

api_router.include_router(
    categories.router,
    prefix="/categories",
    tags=["Categories"],
)
api_router.include_router(
    financial_dashboard.router,
    prefix="/financial-dashboard",
    tags=["Financial Dashboard"],
)


@api_router.get("/health", tags=["System"])
def health_check():
    return {
        "status": "success",
        "message": "Finance Advisor API is running",
        "version": "1.0.0",
    }

