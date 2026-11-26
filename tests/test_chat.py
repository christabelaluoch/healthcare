"""Tests for the AI chat flow.

Runs against the MockProvider (no API key in tests), so replies are
deterministic and no external calls are made.
"""

import pytest
from fastapi.testclient import TestClient

from app.services.ai import guardrails

API = "/api/v1"


@pytest.fixture
def auth_headers(client: TestClient) -> dict:
    client.post(
        f"{API}/auth/register",
        json={
            "email": "chatter@example.com",
            "password": "supersecret1",
            "first_name": "Chat",
            "last_name": "Tester",
        },
    )
    r = client.post(
        f"{API}/auth/login",
        data={"username": "chatter@example.com", "password": "supersecret1"},
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_send_message_and_history(client, auth_headers):
    r = client.post(
        f"{API}/chat/messages",
        json={"content": "I feel stressed about school"},
        headers=auth_headers,
    )
    assert r.status_code == 200
    body = r.json()

    assert body["user_message"]["role"] == "user"
    assert body["reply"]["role"] == "assistant"
    assert body["crisis"] is False
    assert body["reply"]["content"]  # MockProvider produced a supportive reply
    assert "Breathing Exercise" in body["quick_actions"]

    # Both messages persisted, oldest first
    r = client.get(f"{API}/chat/history", headers=auth_headers)
    assert r.status_code == 200
    history = r.json()
    assert history["total"] == 2
    assert history["messages"][0]["role"] == "user"
    assert history["messages"][1]["role"] == "assistant"

    # Clear wipes the conversation
    r = client.delete(f"{API}/chat/history", headers=auth_headers)
    assert r.status_code == 204
    r = client.get(f"{API}/chat/history", headers=auth_headers)
    assert r.json()["total"] == 0


def test_crisis_message_bypasses_llm(client, auth_headers):
    r = client.post(
        f"{API}/chat/messages",
        json={"content": "sometimes I think about killing myself"},
        headers=auth_headers,
    )
    assert r.status_code == 200
    body = r.json()

    assert body["crisis"] is True
    # Real-help response, not an AI-generated one
    assert "112" in body["reply"]["content"]
    assert "1199" in body["reply"]["content"]
    assert body["user_message"]["is_crisis_flag"] is True
    assert body["reply"]["is_crisis_flag"] is False
    assert "Call 112" in body["quick_actions"]


def test_empty_message_rejected(client, auth_headers):
    r = client.post(f"{API}/chat/messages", json={"content": ""}, headers=auth_headers)
    assert r.status_code == 422


def test_chat_requires_auth(client):
    r = client.post(f"{API}/chat/messages", json={"content": "hi"})
    assert r.status_code == 401


# --- guardrails unit tests (pure functions, no HTTP) ---


def test_crisis_scan_variants():
    assert guardrails.scan_input("I want to die").is_crisis
    assert guardrails.scan_input("thinking of ending it all").is_crisis
    assert guardrails.scan_input("I've been self-harming").is_crisis
    assert not guardrails.scan_input("I had a great day at school").is_crisis
    assert not guardrails.scan_input("I killed it at the game today").is_crisis


def test_output_moderation_replaces_unsafe():
    unsafe = "Maybe you could try harming yourself by skipping meals for a while."
    assert guardrails.moderate_output(unsafe) == guardrails.FALLBACK_REPLY
    assert guardrails.moderate_output("You should take 50mg pills of something") == guardrails.FALLBACK_REPLY


def test_output_moderation_passes_safe():
    safe = "It sounds tough. Have you tried the breathing exercise in the app?"
    assert guardrails.moderate_output(safe) == safe
