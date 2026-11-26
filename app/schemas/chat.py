"""AI chat Pydantic schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ChatMessageIn(BaseModel):
    """POST /chat/messages body."""

    content: str = Field(min_length=1, max_length=2000)


class ChatMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str  # "user" | "assistant"
    content: str
    is_crisis_flag: bool
    created_at: datetime


class ChatReplyOut(BaseModel):
    """Response to POST /chat/messages — both messages plus UI hints."""

    user_message: ChatMessageOut
    reply: ChatMessageOut
    crisis: bool
    quick_actions: list[str]


class ChatHistoryOut(BaseModel):
    messages: list[ChatMessageOut]
    total: int
