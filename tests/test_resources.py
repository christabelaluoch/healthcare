"""Tests for wellness resources and favorites."""

import pytest
from fastapi.testclient import TestClient

API = "/api/v1"


@pytest.fixture
def auth_headers(client: TestClient) -> dict:
    client.post(
        f"{API}/auth/register",
        json={
            "email": "reader@example.com",
            "password": "supersecret1",
            "first_name": "Resource",
            "last_name": "Reader",
        },
    )
    r = client.post(
        f"{API}/auth/login",
        data={"username": "reader@example.com", "password": "supersecret1"},
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_list_resources(client, auth_headers):
    r = client.get(f"{API}/resources", headers=auth_headers)
    assert r.status_code == 200
    resources = r.json()
    assert len(resources) == 4
    titles = {r["title"] for r in resources}
    assert "Managing Anxiety" in titles and "When to Seek Help" in titles


def test_filter_by_category(client, auth_headers):
    r = client.get(f"{API}/resources?category=anxiety", headers=auth_headers)
    assert r.status_code == 200
    resources = r.json()
    assert len(resources) == 1
    assert resources[0]["title"] == "Managing Anxiety"


def test_get_single_resource(client, auth_headers):
    r = client.get(f"{API}/resources/1", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["content"]  # full article body present

    r = client.get(f"{API}/resources/999", headers=auth_headers)
    assert r.status_code == 404


def test_favorite_flow(client, auth_headers):
    # add
    r = client.post(f"{API}/resources/1/favorite", headers=auth_headers)
    assert r.status_code == 201
    assert r.json() == {"resource_id": 1, "favorited": True}

    # idempotent re-add
    r = client.post(f"{API}/resources/1/favorite", headers=auth_headers)
    assert r.status_code == 201

    # second article
    client.post(f"{API}/resources/2/favorite", headers=auth_headers)

    # favorites list, newest first
    r = client.get(f"{API}/resources/favorites", headers=auth_headers)
    assert r.status_code == 200
    favorites = r.json()
    assert [f["id"] for f in favorites] == [2, 1]

    # remove
    r = client.delete(f"{API}/resources/1/favorite", headers=auth_headers)
    assert r.status_code == 204

    # idempotent remove
    r = client.delete(f"{API}/resources/1/favorite", headers=auth_headers)
    assert r.status_code == 204

    r = client.get(f"{API}/resources/favorites", headers=auth_headers)
    assert [f["id"] for f in r.json()] == [2]


def test_favorite_missing_resource_404(client, auth_headers):
    r = client.post(f"{API}/resources/999/favorite", headers=auth_headers)
    assert r.status_code == 404


def test_resources_require_auth(client):
    r = client.get(f"{API}/resources")
    assert r.status_code == 401
