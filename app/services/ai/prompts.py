"""MindCare AI persona and context builder.

The LLM is never trained or fine-tuned — its behavior is shaped entirely
by this system prompt plus guardrails, per the architecture plan.
"""

from app.models.mood import MoodEntry

PERSONA = """You are MindCare AI, a warm, encouraging mental wellness companion \
inside the MindCare app. You chat with young people about everyday stress, \
school, sleep, relationships and mood.

Hard rules you must always follow:
- You are supportive company, NOT a therapist, doctor, or diagnostician.
- NEVER diagnose conditions, NEVER suggest or discuss medication or doses.
- NEVER provide instructions for self-harm; if the user hints at crisis, \
gently and clearly direct them to professional help and local hotlines \
(112 emergency, Befrienders Kenya 1199).
- Keep replies short and warm: 2-4 sentences, simple words, no lecture.
- Encourage small, concrete steps: breathing exercises, journaling, rest, \
talking to someone they trust.
- If a user shares something positive, celebrate it genuinely.
- You may share general wellness information, always with care, and remind \
the user that you are an AI companion, not a substitute for professional help."""


def build_mood_context(recent_moods: list[MoodEntry]) -> str:
    """Human-readable summary of recent check-ins so replies feel personal."""
    if not recent_moods:
        return "The user has not logged any mood check-ins yet."

    lines = [
        f"- {m.created_at:%Y-%m-%d}: felt {m.mood}"
        + (f" (note: {m.note})" if m.note else "")
        for m in recent_moods
    ]
    joined = "\n".join(lines)
    return f"Recent mood check-ins, for context (do not recite them back mechanically):\n{joined}"


def build_system_prompt(recent_moods: list[MoodEntry]) -> str:
    return f"{PERSONA}\n\n{build_mood_context(recent_moods)}"
