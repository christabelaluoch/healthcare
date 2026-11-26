"""MindCare AI chat endpoints (AI chat screen)."""

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.core.limits import limiter
from app.models.user import User
from app.schemas.chat import ChatHistoryOut, ChatMessageIn, ChatReplyOut
from app.services import chat_service

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/messages", response_model=ChatReplyOut)
@limiter.limit("10/minute")  # LLM cost protection
def send_message(
    request: Request,
    data: ChatMessageIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ChatReplyOut:
    """Send a message to MindCare AI and receive a guarded reply.

    Crisis language is detected before the LLM runs; the AI is bypassed and
    a real-help response with hotlines is returned instead.
    """
    return chat_service.send_message(db, user=current_user, data=data)


@router.get("/history", response_model=ChatHistoryOut)
def get_history(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ChatHistoryOut:
    """Conversation history, oldest first."""
    return chat_service.get_history(db, user=current_user, limit=limit, offset=offset)


@router.delete("/history", status_code=status.HTTP_204_NO_CONTENT)
def clear_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Delete every message in the user's conversation (privacy by design)."""
    chat_service.clear_history(db, user=current_user)
