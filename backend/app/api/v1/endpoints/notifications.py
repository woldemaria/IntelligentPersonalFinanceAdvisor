from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.permissions import get_current_active_user
from app.models.user import User
from app.services.notification_service import (
    get_user_notifications,
    mark_notification_as_read,
    mark_all_notifications_as_read,
    delete_notification,
    get_notification_summary,
)


router = APIRouter()


@router.get("/")
def list_notifications(
    unread_only: bool = Query(default=False),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """List notifications for the authenticated user."""
    return get_user_notifications(
        db=db,
        user_id=current_user.id,
        unread_only=unread_only,
    )


@router.get("/summary")
def notification_summary(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Return notification counts."""
    return get_notification_summary(db=db, user_id=current_user.id)


@router.post("/{notification_id}/read")
def mark_read(
    notification_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Mark a notification as read."""
    return mark_notification_as_read(
        db=db,
        notification_id=notification_id,
        user_id=current_user.id,
    )


@router.post("/read-all")
def mark_all_read(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Mark all notifications as read."""
    return mark_all_notifications_as_read(
        db=db,
        user_id=current_user.id,
    )


@router.delete("/{notification_id}")
def remove_notification(
    notification_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Delete a notification."""
    return delete_notification(
        db=db,
        notification_id=notification_id,
        user_id=current_user.id,
    )
