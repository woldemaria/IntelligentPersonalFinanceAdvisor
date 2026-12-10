
import logging

from sqlalchemy.orm import Session

from app.models.chat_history import ChatHistory
from app.models.chatbot_memory import ChatbotMemory
from app.ai.chatbot.gemini.gemini_service import gemini_service
from app.ai.chatbot.memory.conversation_memory import (
    is_sensitive_message,
)

logger = logging.getLogger(__name__)

MAX_MESSAGES_PER_SUMMARY = 30
MAX_SUMMARY_LENGTH = 3000


def get_user_memory(
    db: Session,
    user_id: int,
) -> ChatbotMemory | None:
    """Retrieve the long-term memory belonging to one user."""

    return (
        db.query(ChatbotMemory)
        .filter(ChatbotMemory.user_id == user_id)
        .first()
    )


def get_user_memory_summary(
    db: Session,
    user_id: int,
) -> str:
    """Return the saved summary or an empty string."""

    memory = get_user_memory(db, user_id)

    if memory is None:
        return ""

    return memory.summary or ""


def update_user_memory_summary(
    db: Session,
    user_id: int,
) -> str:
    """
    Summarize new conversation messages and update the user's memory.

    Only messages newer than the last summarized message are processed.
    """

    memory = get_user_memory(db, user_id)

    if memory is None:
        memory = ChatbotMemory(
            user_id=user_id,
            summary="",
            last_summarized_message_id=None,
        )
        db.add(memory)
        db.flush()

    query = db.query(ChatHistory).filter(
        ChatHistory.user_id == user_id,
    )

    if memory.last_summarized_message_id is not None:
        query = query.filter(
            ChatHistory.id > memory.last_summarized_message_id
        )

    new_messages = (
        query
        .order_by(ChatHistory.id.asc())
        .limit(MAX_MESSAGES_PER_SUMMARY)
        .all()
    )

    usable_messages = [
        message
        for message in new_messages
        if message.role in ("user", "assistant")
        and not is_sensitive_message(message.message)
        and message.message.strip()
    ]

    if not new_messages:
        db.commit()
        return memory.summary or ""

    if not usable_messages:
        memory.last_summarized_message_id = new_messages[-1].id
        db.commit()
        return memory.summary or ""

    conversation_text = "\n".join(
        f"{message.role.upper()}: {message.message[:1500]}"
        for message in usable_messages
    )

    prompt = f"""
You maintain a concise long-term memory for a personal finance chatbot.

EXISTING MEMORY:
{memory.summary or "No existing memory."}

NEW CONVERSATION MESSAGES:
{conversation_text}

TASK:
Update the existing memory using the new conversation messages.

RULES:
1. Preserve useful financial preferences explicitly stated by the user.
2. Preserve explicitly stated financial goals and plans.
3. Preserve relevant user-provided financial circumstances.
4. Distinguish user statements from assistant suggestions.
5. Do not invent income, expenses, balances, debts, or financial goals.
6. Do not treat old financial figures as current unless their date is clear.
7. Do not store passwords, PINs, OTPs, or banking credentials.
8. Remove outdated or contradicted information when appropriate.
9. Keep the summary concise and factual.
10. Return only the updated summary.

UPDATED MEMORY:
""".strip()

    try:
        updated_summary = gemini_service.generate_response(
            prompt=prompt,
            system_instruction=(
                "You are a careful financial conversation memory "
                "summarizer. Never invent personal information."
            ),
        )

        if not updated_summary or not updated_summary.strip():
            raise RuntimeError("Gemini returned an empty memory summary.")

        memory.summary = updated_summary.strip()[:MAX_SUMMARY_LENGTH]

        memory.last_summarized_message_id = new_messages[-1].id

        db.commit()
        db.refresh(memory)

        return memory.summary

    except Exception:
        db.rollback()

        logger.exception(
            "Could not update chatbot memory for user %s.",
            user_id,
        )

        raise


def delete_user_memory(
    db: Session,
    user_id: int,
) -> bool:
    """Delete only the long-term summary, not conversation history."""

    memory = get_user_memory(db, user_id)

    if memory is None:
        return False

    db.delete(memory)
    db.commit()

    return True
