
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


NotificationType = Literal[
    "budget_warning",
    "budget_exceeded",
    "unusual_spending",
    "savings_progress",
    "debt_reminder",
    "general",
]

NotificationPriority = Literal[
    "low",
    "medium",
    "high",
    "critical",
]


class NotificationBase(BaseModel):
    title: str = Field(
        min_length=2,
        max_length=150,
    )

    message: str = Field(
        min_length=2,
        max_length=2000,
    )

    notification_type: NotificationType = "general"

    priority: NotificationPriority = "medium"

    action_url: str | None = Field(
        default=None,
        max_length=500,
    )


class NotificationCreate(NotificationBase):
    user_id: int = Field(gt=0)


class NotificationUpdate(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )

    message: str | None = Field(
        default=None,
        min_length=2,
        max_length=2000,
    )

    notification_type: NotificationType | None = None

    priority: NotificationPriority | None = None

    is_read: bool | None = None

    action_url: str | None = Field(
        default=None,
        max_length=500,
    )


class NotificationResponse(NotificationBase):
    id: int
    user_id: int
    is_read: bool
    created_at: datetime
    read_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class NotificationListResponse(BaseModel):
    notifications: list[NotificationResponse]
    total: int
    unread_count: int


class NotificationReadRequest(BaseModel):
    is_read: bool


class NotificationSummaryResponse(BaseModel):
    total_notifications: int
    unread_notifications: int
    read_notifications: int
    high_priority_notifications: int
    critical_notifications: int
