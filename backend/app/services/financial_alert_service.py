
from datetime import date
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.budget import Budget
from app.models.savings_goal import SavingsGoal
from app.models.debt import Debt
from app.models.notification import Notification

from app.schemas.notification import NotificationCreate

from app.services.notification_service import create_notification


def _notification_exists_today(
    db: Session,
    user_id: int,
    title: str,
) -> bool:
    """Prevent duplicate notifications with the same title on one day."""

    return (
        db.query(Notification.id)
        .filter(
            Notification.user_id == user_id,
            Notification.title == title,
            func.date(Notification.created_at) == date.today().isoformat(),
        )
        .first()
        is not None
    )


def _create_alert(
    db: Session,
    user_id: int,
    title: str,
    message: str,
    notification_type: str,
    priority: str,
    action_url: str | None = None,
) -> Notification | None:
    """Create an alert only if it has not already been created today."""

    if _notification_exists_today(db, user_id, title):
        return None

    notification_data = NotificationCreate(
        user_id=user_id,
        title=title,
        message=message,
        notification_type=notification_type,
        priority=priority,
        action_url=action_url,
    )

    return create_notification(db, notification_data)


def check_budget_alerts(
    db: Session,
    user_id: int,
) -> list[Notification]:
    """Generate alerts when a budget approaches or exceeds its limit."""

    budgets = (
        db.query(Budget)
        .filter(
            Budget.user_id == user_id,
            Budget.is_active.is_(True),
        )
        .all()
    )

    generated_alerts = []

    for budget in budgets:
        if budget.amount <= 0:
            continue

        percentage = (
            Decimal(str(budget.spent_amount))
            / Decimal(str(budget.amount))
        ) * Decimal("100")

        if percentage >= 100:
            title = f"Budget exceeded: {budget.name}"
            message = (
                f"You have exceeded your {budget.name} budget. "
                f"You have spent {percentage:.1f}% of your "
                f"allocated {budget.currency} {budget.amount}."
            )
            priority = "high"

        elif percentage >= 80:
            title = f"Budget warning: {budget.name}"
            message = (
                f"You have used {percentage:.1f}% of your "
                f"{budget.name} budget. Consider reducing "
                f"your spending to stay within your limit."
            )
            priority = "medium"

        else:
            continue

        notification = _create_alert(
            db=db,
            user_id=user_id,
            title=title,
            message=message,
            notification_type=(
                "budget_exceeded"
                if percentage >= 100
                else "budget_warning"
            ),
            priority=priority,
            action_url="/budgets",
        )

        if notification is not None:
            generated_alerts.append(notification)

    return generated_alerts


def check_savings_goal_alerts(
    db: Session,
    user_id: int,
) -> list[Notification]:
    """Generate notifications when savings goals reach milestones."""

    goals = (
        db.query(SavingsGoal)
        .filter(
            SavingsGoal.user_id == user_id,
            SavingsGoal.status == "active",
        )
        .all()
    )

    generated_alerts = []

    milestones = [25, 50, 75, 100]

    for goal in goals:
        if goal.target_amount <= 0:
            continue

        percentage = (
            Decimal(str(goal.saved_amount))
            / Decimal(str(goal.target_amount))
        ) * Decimal("100")

        reached_milestones = [
            milestone
            for milestone in milestones
            if percentage >= milestone
        ]

        if not reached_milestones:
            continue

        milestone = max(reached_milestones)

        title = (
            f"Savings milestone: {goal.name} "
            f"({milestone}%)"
        )

        message = (
            f"Congratulations! Your {goal.name} savings goal "
            f"has reached {milestone}% completion. "
            f"You have saved {goal.currency} {goal.saved_amount} "
            f"out of {goal.currency} {goal.target_amount}."
        )

        notification = _create_alert(
            db=db,
            user_id=user_id,
            title=title,
            message=message,
            notification_type="savings_progress",
            priority="high" if milestone == 100 else "medium",
            action_url="/savings-goals",
        )

        if notification is not None:
            generated_alerts.append(notification)

    return generated_alerts


def check_debt_reminders(
    db: Session,
    user_id: int,
    days_before: int = 7,
) -> list[Notification]:
    """Generate reminders for debts approaching their due dates."""

    if days_before < 0:
        raise ValueError("days_before cannot be negative.")

    today = date.today()

    debts = (
        db.query(Debt)
        .filter(
            Debt.user_id == user_id,
            Debt.status == "active",
            Debt.due_date.is_not(None),
            Debt.due_date >= today,
        )
        .all()
    )

    generated_alerts = []

    for debt in debts:
        days_remaining = (debt.due_date - today).days

        if days_remaining > days_before:
            continue

        title = f"Debt payment reminder: {debt.name}"

        message = (
            f"Your debt payment for {debt.name} is due in "
            f"{days_remaining} day(s). "
            f"Outstanding balance: {debt.currency} "
            f"{debt.outstanding_balance}."
        )

        notification = _create_alert(
            db=db,
            user_id=user_id,
            title=title,
            message=message,
            notification_type="debt_reminder",
            priority="high" if days_remaining <= 2 else "medium",
            action_url="/debts",
        )

        if notification is not None:
            generated_alerts.append(notification)

    return generated_alerts


def run_financial_alert_checks(
    db: Session,
    user_id: int,
) -> dict:
    """Run all currently implemented financial alert checks."""

    budget_alerts = check_budget_alerts(db, user_id)
    savings_alerts = check_savings_goal_alerts(db, user_id)
    debt_alerts = check_debt_reminders(db, user_id)

    return {
        "budget_alerts": len(budget_alerts),
        "savings_alerts": len(savings_alerts),
        "debt_alerts": len(debt_alerts),
        "total_alerts": (
            len(budget_alerts)
            + len(savings_alerts)
            + len(debt_alerts)
        ),
    }
