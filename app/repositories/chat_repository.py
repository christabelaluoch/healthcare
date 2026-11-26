"""Chat repository — the only place that queries chat tables."""

from sqlalchemy import func as sa_func
from sqlalchemy.orm import Session

from app.models.chat import ChatConversation, ChatMessage

MAX_HISTORY_FOR_LLM = 10


def get_or_create_conversation(db: Session, *, user_id: int) -> ChatConversation:
    conversation = (
        db.query(ChatConversation).filter(ChatConversation.user_id == user_id).first()
    )
    if conversation is None:
        conversation = ChatConversation(user_id=user_id)
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
    return conversation


def add_message(
    db: Session, *, conversation_id: int, role: str, content: str, is_crisis_flag: bool = False
) -> ChatMessage:
    message = ChatMessage(
        conversation_id=conversation_id,
        role=role,
        content=content,
        is_crisis_flag=is_crisis_flag,
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return message


def recent_messages(
    db: Session, *, conversation_id: int, limit: int = MAX_HISTORY_FOR_LLM
) -> list[ChatMessage]:
    """Most recent `limit` messages in chronological (oldest-first) order."""
    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.conversation_id == conversation_id)
        .order_by(ChatMessage.id.desc())
        .limit(limit)
        .all()
    )
    return list(reversed(messages))


def list_history(
    db: Session, *, conversation_id: int, limit: int = 100, offset: int = 0
) -> tuple[list[ChatMessage], int]:
    total = (
        db.query(sa_func.count(ChatMessage.id))
        .filter(ChatMessage.conversation_id == conversation_id)
        .scalar()
        or 0
    )
    items = (
        db.query(ChatMessage)
        .filter(ChatMessage.conversation_id == conversation_id)
        .order_by(ChatMessage.id.asc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return items, total


def clear_messages(db: Session, *, conversation_id: int) -> None:
    db.query(ChatMessage).filter(ChatMessage.conversation_id == conversation_id).delete()
    db.commit()
