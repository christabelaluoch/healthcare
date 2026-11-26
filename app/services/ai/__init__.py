"""AI subsystem: LLM providers, prompts, and safety guardrails.

Everything the AI feature does flows through guardrails:
    input scan -> (crisis path | provider.generate) -> output moderation
"""
