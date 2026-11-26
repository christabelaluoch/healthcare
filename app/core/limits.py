"""Rate limiting (slowapi).

Strictest limits on expensive/abuse-prone endpoints:
- /auth/login    : 5/minute  (brute-force protection)
- /chat/messages : 10/minute (LLM cost protection)
- everything else: default 120/minute

Tests disable the limiter via `limiter.enabled = False` in conftest.
"""

from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address, default_limits=["120/minute"])
