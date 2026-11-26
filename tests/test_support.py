"""Tests for the support directory (helplines + centers)."""

import pytest
from fastapi.testclient import TestClient

API = "/api/v1"


@pytest.fixture
def auth_headers(client: TestClient) -> dict:
    client.post(
        f"{API}/auth/register",
        json={
            "email": "support@example.com",
            "password": "supersecret1",
            "first_name": "Support",
            "last_name": "Seeker",
        },
    )
    r = client.post(
        f"{API}/auth/login",
        data={"username": "support@example.com", "password": "supersecret1"},
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_helplines_include_critical_numbers(client, auth_headers):
    r = client.get(f"{API}/support/helplines", headers=auth_headers)
    assert r.status_code == 200
    helplines = r.json()
    phones = {h["phone"] for h in helplines}
    assert "112" in phones  # emergency
    assert "1199" in phones  # Befrienders Kenya


def test_list_centers_and_city_filter(client, auth_headers):
    r = client.get(f"{API}/support/centers", headers=auth_headers)
    assert r.status_code == 200
    assert len(r.json()) >= 4

    r = client.get(f"{API}/support/centers?city=Nairobi", headers=auth_headers)
    assert r.status_code == 200
    assert all(c["city"] == "Nairobi" for c in r.json())
    assert len(r.json()) == 3


def test_support_requires_auth(client):
    r = client.get(f"{API}/support/helplines")
    assert r.status_code == 401
    r = client.get(f"{API}/support/centers")
    assert r.status_code == 401
