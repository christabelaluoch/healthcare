"""AI chat orchestration — the guarded pipeline from the architecture doc:

    user message -> guardrails input scan
        -> crisis path : canned real-help response (LLM bypassed entirely)
        -> safe path   : persona + mood context + history -> LLM -> output scan
    -> persist both messages -> reply + quick-action chips
"""

from sqlalchemy.orm import Session

from app.models.chat import ChatMessage
from app.models.user import User
from app.repositories import chat_repository, mood_repository
from app.schemas.chat import ChatHistoryOut, ChatMessageIn, ChatMessageOut, ChatReplyOut
from app.services.ai import guardrails, prompts
from app.services.ai.provider import LLMError, get_llm_provider

MOOD_CONTEXT_COUNT = 7


def _to_message_out(message: ChatMessage) -> ChatMessageOut:
    return ChatMessageOut.model_validate(message)


def _generate_reply(user: User, history: list[ChatMessage], content: str, db: Session) -> str:
    """Safe path: build persona + context, call the provider, moderate output."""
    recent_moods = mood_repository.list_all_for_user(db, user_id=user.id)[-MOOD_CONTEXT_COUNT:]
    system_prompt = prompts.build_system_prompt(recent_moods)

    history_dicts = [{"role": m.role, "content": m.content} for m in history]

    try:
        draft = get_llm_provider().generate(system_prompt, history_dicts, content)
    except LLMError:
        draft = (
            "I'm having a little trouble reaching my thoughts right now. "
            "Could you try again in a moment? If you need support in the meantime, "
            "a breathing exercise in the app can help you reset."
        )
    return guardrails.moderate_output(draft)


def send_message(db: Session, *, user: User, data: ChatMessageIn) -> ChatReplyOut:
    scan = guardrails.scan_input(data.content)
    conversation = chat_repository.get_or_create_conversation(db, user_id=user.id)
    history = chat_repository.recent_messages(db, conversation_id=conversation.id)

    if scan.is_crisis:
        # Crisis path: the LLM is NOT called. Immediate real-help response.
        reply_text = guardrails.CRISIS_RESPONSE
        quick_actions = guardrails.crisis_quick_actions()
    else:
        reply_text = _generate_reply(user, history, data.content, db)
        quick_actions = guardrails.default_quick_actions(data.content)

    user_message = chat_repository.add_message(
        db,
        conversation_id=conversation.id,
        role="user",
        content=data.content,
        is_crisis_flag=scan.is_crisis,
    )
    assistant_message = chat_repository.add_message(
        db, conversation_id=conversation.id, role="assistant", content=reply_text
    )

    return ChatReplyOut(
        user_message=_to_message_out(user_message),
        reply=_to_message_out(assistant_message),
        crisis=scan.is_crisis,
        quick_actions=quick_actions,
    )


def get_history(db: Session, *, user: User, limit: int, offset: int) -> ChatHistoryOut:
    conversation = chat_repository.get_or_create_conversation(db, user_id=user.id)
    items, total = chat_repository.list_history(
        db, conversation_id=conversation.id, limit=limit, offset=offset
    )
    return ChatHistoryOut(
        messages=[_to_message_out(m) for m in items],
        total=total,
    )


def clear_history(db: Session, *, user: User) -> None:
    conversation = chat_repository.get_or_create_conversation(db, user_id=user.id)
    chat_repository.clear_messages(db, conversation_id=conversation.id)
