
from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
)
from typing import Annotated


ChatMessage = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=10000,
    ),
]


class ChatbotRequest(BaseModel):
    message: ChatMessage

    conversation_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )

    language: Literal[
        "en",
        "am",
        "auto",
    ] = "auto"


class ChatbotResponse(BaseModel):
    conversation_id: str

    user_message: str

    assistant_response: str

    detected_intent: str | None = None

    detected_scenario: str | None = None

    language: str = "en"

    created_at: datetime


class ChatMessageResponse(BaseModel):
    id: int
    conversation_id: str
    role: Literal["user", "assistant", "system"]
    message: str
    intent: str | None = None
    detected_scenario: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConversationHistoryResponse(BaseModel):
    conversation_id: str

    messages: list[ChatMessageResponse]

    total_messages: int

    model_config = ConfigDict(from_attributes=True)


class ChatbotIntentResponse(BaseModel):
    intent: str
    confidence: float = Field(
        ge=0,
        le=1,
    )
    entities: dict[str, object] = Field(
        default_factory=dict,
    )
    detected_scenario: str | None = None
class ConversationSummaryResponse(BaseModel):
    conversation_id: str
    last_message: str
    last_message_at: datetime
    total_messages: int
    detected_intent: str | None = None

    model_config = ConfigDict(from_attributes=True)


class ConversationListResponse(BaseModel):
    conversations: list[ConversationSummaryResponse]
    total_conversations: int
class ConversationDeleteResponse(BaseModel):
    message: str
    conversation_id: str
    deleted_messages: int
class ChatbotMemoryResponse(BaseModel):
    memory_context: str
    total_messages: int


class ChatbotMemoryClearResponse(BaseModel):
    message: str
    deleted_messages: int
