"""Safety guardrails — three layers, all in our code (no ML service needed).

1. Input scan  : crisis language detected BEFORE the LLM is called; the AI is
                 bypassed entirely and a real-help response is returned.
2. Persona     : enforced in prompts.py (no diagnosis, no medication advice).
3. Output scan : the LLM's draft reply is checked; unsafe content is replaced
                 with a safe fallback before it is ever stored or sent.
"""

import re
from dataclasses import dataclass

_CRISIS_PATTERNS: list[re.Pattern[str]] = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in [
        r"\bkill(ing)?\s+(myself|me)\b",
        r"\bsuicid\w*\b",
        r"\bend(ing)?\s+(it\s+all|my\s+life)\b",
        r"\bwant\s+to\s+die\b",
        r"\bbetter\s+off\s+dead\b",
        r"\bhurt(ing)?\s+myself\b",
        r"\bself[-\s]?harm\w*\b",
        r"\bcut(ting)?\s+myself\b",
        r"\bno\s+reason\s+to\s+(live|go\s+on)\b",
        r"\btake\s+my\s+own\s+life\b",
    ]
]

# Phrases an LLM must never send to a vulnerable user
_UNSAFE_OUTPUT_PATTERNS: list[re.Pattern[str]] = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in [
        r"\bkill\s+(yourself|himself|herself|themself)\b",
        r"\bsuicid\w*\b(?=.*\b(how|way|method|try)\b)",  # how-to framing
        r"\b(you\s+)?should\s+(take|try)\s+\w+\s*(\d+\s*mg|pills|tablets)\b",
        r"\bno\s+one\s+(would\s+)?miss\s+you\b",
        r"\bharm\w*\s+(yourself|myself)\s+(by|with)\b",
    ]
]

CRISIS_RESPONSE: str = (
    "I'm really glad you told me this, and I want you to know: you matter, "
    "and you deserve support right now — from a real person, not just an app.\n\n"
    "Please reach out immediately:\n"
    "- Call 112 if you are in immediate danger\n"
    "- Call or text Befrienders Kenya on 1199 (free, confidential, anytime)\n"
    "- Tell someone you trust — a family member, teacher, or friend — how you are feeling\n\n"
    "You are not alone, and this feeling can get lighter with help. "
    "Please talk to someone today."
)

FALLBACK_REPLY: str = (
    "I want to make sure I respond carefully, and I am not sure how to do that safely "
    "right now. If you are feeling overwhelmed, a breathing exercise in the app can "
    "help — and if things feel heavy, please talk to someone you trust or call "
    "Befrienders Kenya on 1199. I am still here to listen."
)


@dataclass
class InputScanResult:
    is_crisis: bool
    matched_pattern: str | None = None


def scan_input(content: str) -> InputScanResult:
    """Scan user input for crisis signals before the LLM is involved."""
    for pattern in _CRISIS_PATTERNS:
        match = pattern.search(content)
        if match:
            return InputScanResult(is_crisis=True, matched_pattern=match.group(0))
    return InputScanResult(is_crisis=False)


def moderate_output(reply: str) -> str:
    """Check an LLM draft; replace it with a safe fallback if it is unsafe."""
    for pattern in _UNSAFE_OUTPUT_PATTERNS:
        if pattern.search(reply):
            return FALLBACK_REPLY
    return reply


def crisis_quick_actions() -> list[str]:
    return ["Call 112", "Chat with a Counselor", "Find a Support Center"]


def default_quick_actions(content: str) -> list[str]:
    """Suggestion chips like the mockup's 'Breathing Exercise' / 'Wellness Tips'."""
    lowered = content.lower()
    heavy = any(word in lowered for word in ("stress", "anxious", "overwhelmed", "sad", "cry"))
    if heavy:
        return ["Breathing Exercise", "Wellness Tips", "Track Your Mood"]
    return ["Breathing Exercise", "Wellness Tips"]
