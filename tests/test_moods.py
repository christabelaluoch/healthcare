"""Tests for mood check-ins."""

import pytest
from fastapi.testclient import TestClient

API = "/api/v1"


@pytest.fixture
def auth_headers(client: TestClient) -> dict:
    client.post(
        f"{API}/auth/register",
        json={
            "email": "mooduser@example.com",
            "password": "supersecret1",
            "first_name": "Mood",
            "last_name": "Tester",
        },
    )
    r = client.post(
        f"{API}/auth/login",
        data={"username": "mooduser@example.com", "password": "supersecret1"},
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_save_and_list_check_ins(client, auth_headers):
    # happy -> valence 5
    r = client.post(
        f"{API}/moods", json={"mood": "happy", "note": "sunny day"}, headers=auth_headers
    )
    assert r.status_code == 201
    body = r.json()
    assert body["mood"] == "happy"
    assert body["valence_score"] == 5
    assert body["note"] == "sunny day"

    # stressed -> valence 2
    r = client.post(f"{API}/moods", json={"mood": "stressed"}, headers=auth_headers)
    assert r.json()["valence_score"] == 2

    # history paginated, newest first
    r = client.get(f"{API}/moods?limit=1", headers=auth_headers)
    assert r.status_code == 200
    listing = r.json()
    assert listing["total"] == 2
    assert len(listing["items"]) == 1
    assert listing["items"][0]["mood"] == "stressed"


def test_today_check_ins(client, auth_headers):
    client.post(f"{API}/moods", json={"mood": "calm"}, headers=auth_headers)
    r = client.get(f"{API}/moods/today", headers=auth_headers)
    assert r.status_code == 200
    items = r.json()
    assert len(items) == 1
    assert items[0]["mood"] == "calm"


def test_invalid_mood_rejected(client, auth_headers):
    r = client.post(f"{API}/moods", json={"mood": "ecstatic"}, headers=auth_headers)
    assert r.status_code == 422


def test_moods_require_auth(client):
    r = client.get(f"{API}/moods")
    assert r.status_code == 401
