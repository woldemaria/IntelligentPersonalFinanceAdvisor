
from sqlalchemy.orm import Session

from app.ai.chatbot.context.financial_context import (
    build_financial_context,
)
from app.ai.chatbot.memory.conversation_memory import (
    build_memory_context,
)
from app.services.chatbot_memory_service import (
    get_user_memory_summary,
)


def build_complete_context(
    db: Session,
    user_id: int,
) -> dict[str, str]:
    """Build financial, recent conversation, and long-term memory context."""

    try:
        financial_context = build_financial_context(
            db=db,
            user_id=user_id,
        )
    except Exception:
        financial_context = (
            "Financial information is currently unavailable. "
            "Do not invent financial figures."
        )

    try:
        memory_context = build_memory_context(
            db=db,
            user_id=user_id,
        )
    except Exception:
        memory_context = (
            "Previous conversation memory is unavailable."
        )

    try:
        long_term_memory = get_user_memory_summary(
            db=db,
            user_id=user_id,
        )
    except Exception:
        long_term_memory = ""

    return {
        "financial_context": financial_context,
        "memory_context": memory_context,
        "long_term_memory": long_term_memory,
    }
