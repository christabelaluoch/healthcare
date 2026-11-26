"""Tests for daily challenges and the gratitude journal."""

import pytest
from fastapi.testclient import TestClient

API = "/api/v1"


@pytest.fixture
def auth_headers(client: TestClient) -> dict:
    client.post(
        f"{API}/auth/register",
        json={
            "email": "challenger@example.com",
            "password": "supersecret1",
            "first_name": "Challenge",
            "last_name": "Tester",
        },
    )
    r = client.post(
        f"{API}/auth/login",
        data={"username": "challenger@example.com", "password": "supersecret1"},
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_today_challenge(client, auth_headers):
    r = client.get(f"{API}/challenges/today", headers=auth_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["title"]  # one of the seeded pool
    assert body["completed_today"] is False


def test_complete_challenge_idempotent(client, auth_headers):
    challenge = client.get(f"{API}/challenges/today", headers=auth_headers).json()

    r = client.post(f"{API}/challenges/{challenge['id']}/complete", headers=auth_headers)
    assert r.status_code == 201

    # same day again -> same completion (idempotent)
    r = client.post(f"{API}/challenges/{challenge['id']}/complete", headers=auth_headers)
    assert r.status_code == 201

    # now shows completed today
    body = client.get(f"{API}/challenges/today", headers=auth_headers).json()
    assert body["completed_today"] is True


def test_complete_missing_challenge_404(client, auth_headers):
    r = client.post(f"{API}/challenges/999/complete", headers=auth_headers)
    assert r.status_code == 404


def test_journal_flow(client, auth_headers):
    challenge = client.get(f"{API}/challenges/today", headers=auth_headers).json()

    r = client.post(
        f"{API}/challenges/journal",
        json={"content": "My health, my family, and morning tea.", "challenge_id": challenge["id"]},
        headers=auth_headers,
    )
    assert r.status_code == 201
    assert r.json()["challenge_id"] == challenge["id"]

    r = client.post(
        f"{API}/challenges/journal", json={"content": "Quiet evenings."}, headers=auth_headers
    )
    assert r.status_code == 201

    r = client.get(f"{API}/challenges/journal", headers=auth_headers)
    assert r.status_code == 200
    entries = r.json()
    assert len(entries) == 2
    assert entries[0]["content"] == "Quiet evenings."  # newest first


def test_journal_requires_content(client, auth_headers):
    r = client.post(f"{API}/challenges/journal", json={"content": ""}, headers=auth_headers)
    assert r.status_code == 422


def test_challenges_require_auth(client):
    r = client.get(f"{API}/challenges/today")
    assert r.status_code == 401
