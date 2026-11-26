"""Shared pytest fixtures.

Uses a fresh in-memory SQLite database per test (with FastAPI dependency
overrides) so tests are isolated and never touch the real PostgreSQL DB.
Curated content (exercises, resources, challenges, helplines, centers) is
seeded into each fresh DB.

The `ctx` fixture exposes (client, TestingSessionLocal) for tests that need
direct DB access (e.g. promoting a user to admin).
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401 — register all models on Base.metadata
from app.core.deps import get_db
from app.db.base import Base
from app.main import app
from scripts.seed import (
    seed_centers,
    seed_challenges,
    seed_exercises,
    seed_helplines,
    seed_resources,
)


@pytest.fixture
def ctx() -> tuple[TestClient, sessionmaker]:
    engine = create_engine(
        "sqlite://",  # in-memory SQLite
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    Base.metadata.create_all(bind=engine)

    # Seed curated content so content endpoints have data
    db = TestingSessionLocal()
    try:
        seed_exercises(db)
        seed_resources(db)
        seed_challenges(db)
        seed_helplines(db)
        seed_centers(db)
    finally:
        db.close()

    # Tests make many rapid logins/actions — rate limiter stays off here
    from app.core.limits import limiter

    limiter.enabled = False

    def _override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as client:
        yield client, TestingSessionLocal
    app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def client(ctx) -> TestClient:
    return ctx[0]
