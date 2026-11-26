"""Tests for the personalized plan flow."""

import pytest
from fastapi.testclient import TestClient

API = "/api/v1"


@pytest.fixture
def auth_headers(client: TestClient) -> dict:
    client.post(
        f"{API}/auth/register",
        json={
            "email": "planner@example.com",
            "password": "supersecret1",
            "first_name": "Plan",
            "last_name": "Tester",
        },
    )
    r = client.post(
        f"{API}/auth/login",
        data={"username": "planner@example.com", "password": "supersecret1"},
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_plan_generated_from_heavy_mood(client, auth_headers):
    # A stressed check-in -> "heavy" bank -> breathing first
    client.post(f"{API}/moods", json={"mood": "stressed"}, headers=auth_headers)

    r = client.get(f"{API}/plans/today", headers=auth_headers)
    assert r.status_code == 200
    plan = r.json()
    assert plan["source_mood"] == "stressed"
    assert len(plan["tasks"]) == 3
    assert plan["tasks"][0]["title"].startswith("Try a 5-minute breathing exercise")
    assert plan["progress_pct"] == 0
    assert plan["status"] == "active"


def test_plan_generated_from_positive_mood(client, auth_headers):
    client.post(f"{API}/moods", json={"mood": "happy"}, headers=auth_headers)
    r = client.get(f"{API}/plans/today", headers=auth_headers)
    plan = r.json()
    assert plan["source_mood"] == "happy"
    assert plan["tasks"][0]["task_type"] == "journal"


def test_plan_without_mood_defaults_neutral(client, auth_headers):
    r = client.get(f"{API}/plans/today", headers=auth_headers)
    plan = r.json()
    assert plan["source_mood"] is None
    assert len(plan["tasks"]) == 3


def test_toggle_tasks_and_progress(client, auth_headers):
    plan = client.get(f"{API}/plans/today", headers=auth_headers).json()
    task_ids = [t["id"] for t in plan["tasks"]]

    # complete first task -> 33%
    r = client.patch(
        f"{API}/plans/tasks/{task_ids[0]}", json={"is_completed": True}, headers=auth_headers
    )
    assert r.status_code == 200
    body = r.json()
    assert body["progress_pct"] == 33
    assert body["tasks"][0]["is_completed"] is True

    # complete remaining -> 100% and status completed
    for task_id in task_ids[1:]:
        r = client.patch(
            f"{API}/plans/tasks/{task_id}", json={"is_completed": True}, headers=auth_headers
        )
    body = r.json()
    assert body["progress_pct"] == 100
    assert body["status"] == "completed"

    # uncheck -> back to active
    r = client.patch(
        f"{API}/plans/tasks/{task_ids[0]}", json={"is_completed": False}, headers=auth_headers
    )
    assert r.json()["status"] == "active"


def test_cannot_toggle_other_users_task(client, auth_headers):
    # another user creates a plan
    client.post(
        f"{API}/auth/register",
        json={"email": "other@example.com", "password": "supersecret1"},
    )
    r = client.post(
        f"{API}/auth/login", data={"username": "other@example.com", "password": "supersecret1"}
    )
    other_headers = {"Authorization": f"Bearer {r.json()['access_token']}"}
    other_plan = client.get(f"{API}/plans/today", headers=other_headers).json()
    other_task_id = other_plan["tasks"][0]["id"]

    # first user tries to toggle it -> 404 (never leaks existence)
    r = client.patch(
        f"{API}/plans/tasks/{other_task_id}", json={"is_completed": True}, headers=auth_headers
    )
    assert r.status_code == 404


def test_regenerate_replaces_plan(client, auth_headers):
    first = client.get(f"{API}/plans/today", headers=auth_headers).json()
    client.patch(
        f"{API}/plans/tasks/{first['tasks'][0]['id']}",
        json={"is_completed": True},
        headers=auth_headers,
    )
    regenerated = client.post(f"{API}/plans/generate", headers=auth_headers).json()
    assert regenerated["progress_pct"] == 0  # fresh tasks


def test_plans_require_auth(client):
    r = client.get(f"{API}/plans/today")
    assert r.status_code == 401
