"""Routers — HTTP endpoint layer.

Each domain gets a router module (auth.py, moods.py, chat.py, ...).
Routers validate input via schemas, delegate to services, and shape
HTTP responses. They never build database queries directly.
"""
