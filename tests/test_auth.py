"""Tests for the auth flow: register, login, me, refresh."""

API = "/api/v1"


def _register(client, email: str, first_name: str = "Aline"):
    return client.post(
        f"{API}/auth/register",
        json={
            "email": email,
            "password": "supersecret1",
            "first_name": first_name,
            "last_name": "Mwansa",
        },
    )


def _login(client, email: str, password: str = "supersecret1"):
    return client.post(f"{API}/auth/login", data={"username": email, "password": password})


def test_register_login_me_refresh_flow(client):
    # --- register
    r = _register(client, "aline@example.com")
    assert r.status_code == 201
    body = r.json()
    assert body["email"] == "aline@example.com"
    assert body["first_name"] == "Aline"
    assert body["full_name"] == "Aline Mwansa"
    assert "password" not in body
    assert "hashed_password" not in body

    # --- duplicate email rejected
    r = _register(client, "aline@example.com")
    assert r.status_code == 409

    # --- login (OAuth2 form: username field carries the email)
    r = _login(client, "aline@example.com")
    assert r.status_code == 200
    tokens = r.json()
    assert tokens["token_type"] == "bearer"
    assert tokens["access_token"] and tokens["refresh_token"]

    # --- me with access token
    r = client.get(
        f"{API}/auth/me", headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )
    assert r.status_code == 200
    assert r.json()["email"] == "aline@example.com"

    # --- update profile
    r = client.patch(
        f"{API}/users/me",
        json={"first_name": "Aline", "avatar_url": "https://example.com/a.png"},
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert r.status_code == 200
    assert r.json()["avatar_url"] == "https://example.com/a.png"

    # --- refresh with the refresh token
    r = client.post(f"{API}/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_login_wrong_password_rejected(client):
    _register(client, "chanda@example.com", first_name="Chanda")
    r = _login(client, "chanda@example.com", password="wrongpassword")
    assert r.status_code == 401


def test_me_requires_token(client):
    r = client.get(f"{API}/auth/me")
    assert r.status_code == 401


def test_refresh_rejects_access_token(client):
    _register(client, "musonda@example.com", first_name="Musonda")
    tokens = _login(client, "musonda@example.com").json()
    r = client.post(f"{API}/auth/refresh", json={"refresh_token": tokens["access_token"]})
    assert r.status_code == 401
