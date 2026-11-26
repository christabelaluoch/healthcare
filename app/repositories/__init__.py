"""Repository layer — the ONLY place that builds database queries.

Repositories wrap SQLAlchemy sessions and return/accept ORM models.
Services call repositories; routers never import repositories directly.
Each domain gets a repository module (users.py, moods.py, ...).
"""
