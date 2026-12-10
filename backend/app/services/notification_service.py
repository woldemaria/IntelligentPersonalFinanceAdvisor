
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.notification import Notification
from app.schemas.notification import (
    NotificationCreate,
    NotificationUpdate,
)


def create_notification(
    db: Session,
    notification_data: NotificationCreate,
) -> Notification:
    """Create a notification for a user."""

    notification = Notification(
        **notification_data.model_dump()
    )

    try:
        db.add(notification)
        db.commit()
        db.refresh(notification)
        return notification

    except Exception:
        db.rollback()
        raise


def get_notification_by_id(
    db: Session,
    notification_id: int,
    user_id: int,
) -> Notification | None:
    """Retrieve a notification belonging to a specific user."""

    return (
        db.query(Notification)
        .filter(
            Notification.id == notification_id,
            Notification.user_id == user_id,
        )
        .first()
    )


def get_user_notifications(
    db: Session,
    user_id: int,
    unread_only: bool = False,
    notification_type: str | None = None,
    skip: int = 0,
    limit: int = 50,
) -> list[Notification]:
    """Retrieve notifications belonging to a user."""

    query = db.query(Notification).filter(
        Notification.user_id == user_id
    )

    if unread_only:
        query = query.filter(
            Notification.is_read.is_(False)
        )

    if notification_type:
        query = query.filter(
            Notification.notification_type == notification_type
        )

    return (
        query.order_by(Notification.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_notification(
    db: Session,
    notification_id: int,
    user_id: int,
    notification_data: NotificationUpdate,
) -> Notification | None:
    """Update a user's notification."""

    notification = get_notification_by_id(
        db,
        notification_id,
        user_id,
    )

    if notification is None:
        return None

    update_data = notification_data.model_dump(
        exclude_unset=True
    )

    for field, value in update_data.items():
        if field == "is_read":
            notification.is_read = value

            if value:
                notification.read_at = datetime.now(timezone.utc)
            else:
                notification.read_at = None

        elif value is not None:
            setattr(notification, field, value)

    try:
        db.commit()
        db.refresh(notification)
        return notification

    except Exception:
        db.rollback()
        raise


def mark_notification_as_read(
    db: Session,
    notification_id: int,
    user_id: int,
) -> Notification | None:
    """Mark a notification as read."""

    notification = get_notification_by_id(
        db,
        notification_id,
        user_id,
    )

    if notification is None:
        return None

    notification.is_read = True
    notification.read_at = datetime.now(timezone.utc)

    try:
        db.commit()
        db.refresh(notification)
        return notification

    except Exception:
        db.rollback()
        raise


def mark_notification_as_unread(
    db: Session,
    notification_id: int,
    user_id: int,
) -> Notification | None:
    """Mark a notification as unread."""

    notification = get_notification_by_id(
        db,
        notification_id,
        user_id,
    )

    if notification is None:
        return None

    notification.is_read = False
    notification.read_at = None

    try:
        db.commit()
        db.refresh(notification)
        return notification

    except Exception:
        db.rollback()
        raise


def mark_all_notifications_as_read(
    db: Session,
    user_id: int,
) -> int:
    """Mark all unread notifications as read."""

    notifications = (
        db.query(Notification)
        .filter(
            Notification.user_id == user_id,
            Notification.is_read.is_(False),
        )
        .all()
    )

    current_time = datetime.now(timezone.utc)

    for notification in notifications:
        notification.is_read = True
        notification.read_at = current_time

    try:
        db.commit()
        return len(notifications)

    except Exception:
        db.rollback()
        raise


def delete_notification(
    db: Session,
    notification_id: int,
    user_id: int,
) -> bool:
    """Delete a notification belonging to a user."""

    notification = get_notification_by_id(
        db,
        notification_id,
        user_id,
    )

    if notification is None:
        return False

    try:
        db.delete(notification)
        db.commit()
        return True

    except Exception:
        db.rollback()
        raise


def delete_all_read_notifications(
    db: Session,
    user_id: int,
) -> int:
    """Delete all read notifications belonging to a user."""

    notifications = (
        db.query(Notification)
        .filter(
            Notification.user_id == user_id,
            Notification.is_read.is_(True),
        )
        .all()
    )

    try:
        count = len(notifications)

        for notification in notifications:
            db.delete(notification)

        db.commit()
        return count

    except Exception:
        db.rollback()
        raise


def get_notification_summary(
    db: Session,
    user_id: int,
) -> dict:
    """Calculate notification statistics for a user."""

    query = db.query(Notification).filter(
        Notification.user_id == user_id
    )

    total = query.count()

    unread = query.filter(
        Notification.is_read.is_(False)
    ).count()

    read = total - unread

    high_priority = query.filter(
        Notification.priority.in_(["high", "critical"]),
        Notification.is_read.is_(False),
    ).count()

    return {
        "total_notifications": total,
        "unread_notifications": unread,
        "read_notifications": read,
        "high_priority_unread": high_priority,
    }
