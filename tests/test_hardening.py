"""Tests for hardening: security headers, rate-limit wiring, docs."""

from fastapi.testclient import TestClient

from app.main import app

API = "/api/v1"


def test_security_headers_present(client: TestClient):
    r = client.get(f"{API}/health")
    assert r.status_code == 200
    assert r.headers["X-Content-Type-Options"] == "nosniff"
    assert r.headers["X-Frame-Options"] == "DENY"
    assert r.headers["Referrer-Policy"] == "no-referrer"


def test_rate_limiter_wired():
    assert app.state.limiter is not None
    assert app.state.limiter.enabled is False  # disabled in tests via conftest


def test_docs_available(client: TestClient):
    r = client.get("/docs")
    assert r.status_code == 200
    r = client.get(f"{API}/openapi.json")
    assert r.status_code == 200
    paths = r.json()["paths"]
    # every domain from the mockups is present in the API
    for fragment in (
        "/auth/register",
        "/moods",
        "/insights/summary",
        "/chat/messages",
        "/exercises",
        "/resources",
        "/plans/today",
        "/challenges/today",
        "/support/helplines",
        "/admin/stats",
    ):
        assert any(fragment in path for path in paths), f"missing {fragment}"
