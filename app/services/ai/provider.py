"""LLM provider abstraction.

The rest of the app never talks to a vendor SDK directly — it asks the
factory for an LLMProvider. Swapping Gemini for OpenAI or Claude later is
an env-var change (LLM_PROVIDER), not a rewrite.
"""

from abc import ABC, abstractmethod
from functools import lru_cache

from app.core.config import settings


class LLMError(Exception):
    """Raised when the provider fails (network, rate limit, auth)."""


class LLMProvider(ABC):
    @abstractmethod
    def generate(self, system_prompt: str, history: list[dict], user_message: str) -> str:
        """Return a full reply for the user message given persona + history.

        history: [{"role": "user"|"assistant", "content": str}, ...] oldest first.
        """


class MockProvider(LLMProvider):
    """Deterministic offline provider — used for tests and dev without an API key.

    Produces supportive canned replies so the whole chat flow (persistence,
    guardrails, quick actions) works end-to-end with zero external calls.
    """

    REPLIES: dict[str, str] = {
        "school": "School pressure can feel like a lot. You are more than your grades. "
        "Would you like to try a short breathing exercise, or write down what is "
        "weighing on you most?",
        "stress": "It sounds like things have been heavy lately. That is completely "
        "normal. A slow breathing exercise can help your body settle — want to try one?",
        "sad": "I am really glad you told me how you are feeling. Sad days are hard. "
        "Would it help to look at some wellness tips, or just talk it through here?",
        "sleep": "Rest matters so much for your mood. A calming bedtime routine and a "
        "breathing exercise before bed can make nights easier.",
        "happy": "That is wonderful to hear! Noticing good moments — like you just did — "
        "is a real skill. What made today go well?",
    }
    DEFAULT: str = (
        "Thank you for sharing that with me. I am here to listen. Would you like to "
        "try a breathing exercise, read a quick wellness tip, or tell me more about "
        "how you are feeling today?"
    )

    def generate(self, system_prompt: str, history: list[dict], user_message: str) -> str:
        lowered = user_message.lower()
        for keyword, reply in self.REPLIES.items():
            if keyword in lowered:
                return reply
        return self.DEFAULT


@lru_cache
def get_llm_provider() -> LLMProvider:
    """Factory: picks the provider from settings.

    Falls back to MockProvider when the configured provider has no API key,
    so the app never crashes just because GEMINI_API_KEY is missing.
    """
    if settings.LLM_PROVIDER == "gemini" and settings.GEMINI_API_KEY:
        from app.services.ai.gemini_provider import GeminiProvider

        return GeminiProvider()
    return MockProvider()
