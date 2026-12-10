
import logging
import re
from sqlalchemy.orm import Session

from app.models.chat_history import ChatHistory

logger = logging.getLogger(__name__)

MAX_MEMORY_MESSAGES = 20
MAX_MESSAGE_LENGTH = 1500

SENSITIVE_PATTERNS = (
    r"\bpassword\b",
    r"\bpasswd\b",
    r"\bpin\b",
    r"\botp\b",
    r"\bsecurity code\b",
    r"\bbank credentials\b",
)


def is_sensitive_message(message: str) -> bool:
    """Check whether a message contains sensitive credential terms."""
    lowered = message.lower()
    return any(
        re.search(pattern, lowered)
        for pattern in SENSITIVE_PATTERNS
    )


def get_recent_memory(
    db: Session,
    user_id: int,
    limit: int = MAX_MEMORY_MESSAGES,
) -> list[ChatHistory]:
    """Retrieve recent messages belonging exclusively to one user."""

    safe_limit = max(1, min(limit, MAX_MEMORY_MESSAGES))

    messages = (
        db.query(ChatHistory)
        .filter(ChatHistory.user_id == user_id)
        .order_by(
            ChatHistory.created_at.desc(),
            ChatHistory.id.desc(),
        )
        .limit(safe_limit)
        .all()
    )

    return [
        message
        for message in reversed(messages)
        if not is_sensitive_message(message.message)
    ]


def build_memory_context(
    db: Session,
    user_id: int,
    limit: int = MAX_MEMORY_MESSAGES,
) -> str:
    """Build a compact memory context from previous conversations."""

    messages = get_recent_memory(
        db=db,
        user_id=user_id,
        limit=limit,
    )

    if not messages:
        return "No previous financial conversation memory is available."

    memory_lines = []

    for message in messages:
        content = message.message.strip()

        if not content:
            continue

        content = content[:MAX_MESSAGE_LENGTH]

        memory_lines.append(
            f"{message.role.upper()}: {content}"
        )

    if not memory_lines:
        return "No usable previous conversation memory is available."

    return "\n".join(memory_lines)


def clear_conversation_memory(
    db: Session,
    user_id: int,
) -> int:
    """
    Delete all chatbot messages and long-term memory for one user.
    Financial records are not affected.
    """

    from app.models.chatbot_memory import ChatbotMemory

    try:
        deleted_count = (
            db.query(ChatHistory)
            .filter(ChatHistory.user_id == user_id)
            .delete(synchronize_session=False)
        )

        db.query(ChatbotMemory).filter(
            ChatbotMemory.user_id == user_id
        ).delete(synchronize_session=False)

        db.commit()

        logger.info(
            "Cleared %s chatbot messages and long-term memory "
            "for user %s.",
            deleted_count,
            user_id,
        )

        return deleted_count

    except Exception:
        db.rollback()
        raise
