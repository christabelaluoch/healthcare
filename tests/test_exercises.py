"""Tests for the breathing exercise library and session logging."""

import pytest
from fastapi.testclient import TestClient

API = "/api/v1"


@pytest.fixture
def auth_headers(client: TestClient) -> dict:
    client.post(
        f"{API}/auth/register",
        json={
            "email": "breather@example.com",
            "password": "supersecret1",
            "first_name": "Breathe",
            "last_name": "Easy",
        },
    )
    r = client.post(
        f"{API}/auth/login",
        data={"username": "breather@example.com", "password": "supersecret1"},
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_list_exercises(client, auth_headers):
    r = client.get(f"{API}/exercises", headers=auth_headers)
    assert r.status_code == 200
    exercises = r.json()
    assert len(exercises) == 4
    box = next(e for e in exercises if e["name"] == "Box Breathing")
    assert box["pattern"] == [
        {"phase": "inhale", "seconds": 4},
        {"phase": "hold", "seconds": 4},
        {"phase": "exhale", "seconds": 4},
        {"phase": "hold_empty", "seconds": 4},
    ]


def test_get_single_exercise(client, auth_headers):
    r = client.get(f"{API}/exercises/1", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["id"] == 1

    r = client.get(f"{API}/exercises/999", headers=auth_headers)
    assert r.status_code == 404


def test_complete_session(client, auth_headers):
    r = client.post(
        f"{API}/exercises/1/complete",
        json={"duration_seconds": 64},
        headers=auth_headers,
    )
    assert r.status_code == 201
    body = r.json()
    assert body["exercise_id"] == 1
    assert body["duration_seconds"] == 64
    assert body["completed_at"] is not None


def test_complete_session_invalid_duration(client, auth_headers):
    r = client.post(
        f"{API}/exercises/1/complete",
        json={"duration_seconds": 0},
        headers=auth_headers,
    )
    assert r.status_code == 422

    r = client.post(
        f"{API}/exercises/999/complete",
        json={"duration_seconds": 60},
        headers=auth_headers,
    )
    assert r.status_code == 404


def test_exercises_require_auth(client):
    r = client.get(f"{API}/exercises")
    assert r.status_code == 401
