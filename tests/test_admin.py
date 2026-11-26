"""Tests for the Admin API (role guard, stats, user management, content CRUD)."""

import pytest
from fastapi.testclient import TestClient

from app.repositories import user_repository

API = "/api/v1"


@pytest.fixture
def ctx_client(ctx) -> TestClient:
    return ctx[0]


@pytest.fixture
def normal_headers(ctx_client: TestClient) -> dict:
    ctx_client.post(
        f"{API}/auth/register",
        json={
            "email": "member@example.com",
            "password": "supersecret1",
            "first_name": "Regular",
            "last_name": "Member",
        },
    )
    r = ctx_client.post(
        f"{API}/auth/login",
        data={"username": "member@example.com", "password": "supersecret1"},
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def admin_headers(ctx) -> dict:
    client, SessionLocal = ctx
    client.post(
        f"{API}/auth/register",
        json={
            "email": "boss@example.com",
            "password": "supersecret1",
            "first_name": "The",
            "last_name": "Admin",
        },
    )
    # promote via DB (no public endpoint creates admins)
    db = SessionLocal()
    try:
        user = user_repository.get_by_email(db, "boss@example.com")
        user.role = "admin"
        db.commit()
    finally:
        db.close()

    r = client.post(
        f"{API}/auth/login",
        data={"username": "boss@example.com", "password": "supersecret1"},
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_stats_forbidden_for_regular_user(ctx_client, normal_headers):
    r = ctx_client.get(f"{API}/admin/stats", headers=normal_headers)
    assert r.status_code == 403


def test_stats_require_auth(ctx_client):
    r = ctx_client.get(f"{API}/admin/stats")
    assert r.status_code == 401


def test_admin_sees_aggregate_stats(ctx_client, normal_headers, admin_headers):
    # generate some activity as a normal user
    ctx_client.post(f"{API}/moods", json={"mood": "happy"}, headers=normal_headers)
    ctx_client.post(f"{API}/chat/messages", json={"content": "hi there"}, headers=normal_headers)

    r = ctx_client.get(f"{API}/admin/stats", headers=admin_headers)
    assert r.status_code == 200
    stats = r.json()
    assert stats["total_users"] >= 2
    assert stats["active_users"] >= 2
    assert stats["total_mood_entries"] >= 1
    assert stats["total_chat_messages"] >= 2  # user + assistant message
    assert any(d["mood"] == "happy" for d in stats["mood_distribution"])


def test_admin_lists_and_deactivates_users(ctx_client, normal_headers, admin_headers):
    r = ctx_client.get(f"{API}/admin/users", headers=admin_headers)
    assert r.status_code == 200
    listing = r.json()
    assert listing["total"] >= 2
    member = next(u for u in listing["items"] if u["email"] == "member@example.com")

    # deactivate the member
    r = ctx_client.patch(
        f"{API}/admin/users/{member['id']}",
        json={"is_active": False},
        headers=admin_headers,
    )
    assert r.status_code == 200
    assert r.json()["is_active"] is False

    # deactivated user can no longer log in
    r = ctx_client.post(
        f"{API}/auth/login",
        data={"username": "member@example.com", "password": "supersecret1"},
    )
    assert r.status_code == 401


def test_admin_cannot_deactivate_self(ctx_client, admin_headers):
    me = ctx_client.get(f"{API}/auth/me", headers=admin_headers).json()
    r = ctx_client.patch(
        f"{API}/admin/users/{me['id']}", json={"is_active": False}, headers=admin_headers
    )
    assert r.status_code == 400


def test_admin_resource_crud(ctx_client, admin_headers, normal_headers):
    # create
    r = ctx_client.post(
        f"{API}/admin/resources",
        json={
            "title": "Coping with Exam Stress",
            "category": "anxiety",
            "summary": "Practical steps for exam season.",
            "content": "Plan early, sleep well, and breathe between study blocks.",
            "read_minutes": 2,
        },
        headers=admin_headers,
    )
    assert r.status_code == 201
    resource = r.json()

    # visible to members
    r = ctx_client.get(f"{API}/resources?category=anxiety", headers=normal_headers)
    titles = [x["title"] for x in r.json()]
    assert "Coping with Exam Stress" in titles

    # update
    r = ctx_client.patch(
        f"{API}/admin/resources/{resource['id']}",
        json={"summary": "Practical steps for exam season — updated."},
        headers=admin_headers,
    )
    assert r.json()["summary"].endswith("updated.")

    # delete
    r = ctx_client.delete(f"{API}/admin/resources/{resource['id']}", headers=admin_headers)
    assert r.status_code == 204
    r = ctx_client.get(f"{API}/resources/{resource['id']}", headers=normal_headers)
    assert r.status_code == 404


def test_member_cannot_crud_resources(ctx_client, normal_headers):
    r = ctx_client.post(
        f"{API}/admin/resources",
        json={"title": "Hacked", "category": "x", "summary": "s", "content": "c"},
        headers=normal_headers,
    )
    assert r.status_code == 403
