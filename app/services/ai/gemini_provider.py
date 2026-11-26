"""Google Gemini provider (free tier) behind the LLMProvider interface."""

import google.generativeai as genai

from app.core.config import settings
from app.services.ai.provider import LLMError, LLMProvider

_HISTORY_ROLE_MAP = {"user": "user", "assistant": "model"}


class GeminiProvider(LLMProvider):
    def __init__(self) -> None:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self._model_name = settings.GEMINI_MODEL
        self._model = genai.GenerativeModel(self._model_name)

    def generate(self, system_prompt: str, history: list[dict], user_message: str) -> str:
        gemini_history = [
            {"role": _HISTORY_ROLE_MAP.get(m["role"], "user"), "parts": [m["content"]]}
            for m in history
        ]
        try:
            chat = self._model.start_chat(history=gemini_history)
            # System prompt travels with each turn — persona stays enforced
            response = chat.send_message(f"{system_prompt}\n\nUser: {user_message}")
            text = (response.text or "").strip()
        except Exception as exc:  # network, rate limit (429), auth errors
            raise LLMError(f"Gemini request failed: {exc}") from exc

        if not text:
            raise LLMError("Gemini returned an empty response")
        return text
