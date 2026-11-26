"""Tests for the insights engine."""

import pytest
from fastapi.testclient import TestClient

API = "/api/v1"


@pytest.fixture
def auth_headers(client: TestClient) -> dict:
    client.post(
        f"{API}/auth/register",
        json={
            "email": "insightsuser@example.com",
            "password": "supersecret1",
            "first_name": "Insight",
            "last_name": "Tester",
        },
    )
    r = client.post(
        f"{API}/auth/login",
        data={"username": "insightsuser@example.com", "password": "supersecret1"},
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_empty_summary(client, auth_headers):
    r = client.get(f"{API}/insights/summary?period=week", headers=auth_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["period"] == "week"
    assert body["total_entries"] == 0
    assert body["average_valence"] == 0.0
    assert body["streak_days"] == 0
    assert body["trend_points"] == []
    assert body["distribution"] == []
    assert any("Check in daily" in i for i in body["insights"])


def test_summary_after_check_ins(client, auth_headers):
    client.post(f"{API}/moods", json={"mood": "happy"}, headers=auth_headers)
    client.post(f"{API}/moods", json={"mood": "calm"}, headers=auth_headers)

    r = client.get(f"{API}/insights/summary?period=week", headers=auth_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["total_entries"] == 2
    assert body["average_valence"] == 4.5  # happy 5 + calm 4
    assert body["streak_days"] == 1

    # one trend dot per active day — both entries are today
    assert len(body["trend_points"]) == 1
    assert body["trend_points"][0]["dominant_mood"] in ("happy", "calm")

    distribution = {d["mood"]: d["count"] for d in body["distribution"]}
    assert distribution == {"happy": 1, "calm": 1}
    assert any("checked in 2 times" in i for i in body["insights"])


def test_periods_validated(client, auth_headers):
    r = client.get(f"{API}/insights/summary?period=decade", headers=auth_headers)
    assert r.status_code == 422


def test_insights_require_auth(client):
    r = client.get(f"{API}/insights/summary")
    assert r.status_code == 401
