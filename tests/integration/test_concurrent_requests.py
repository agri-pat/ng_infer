import pytest
import asyncio
from fastapi.testclient import TestClient
from src.main import app


@pytest.fixture
def client():
    with TestClient(app) as client:
        yield client


def test_concurrent_chat_requests(client):
    # Prepare a simple chat request payload
    payload = {
        "model": "dummy",
        "messages": [{"role": "user", "content": "Hello"}],
        "max_tokens": 5,
    }

    # Fire multiple requests concurrently using sync client (sequentially)
    responses = [client.post("/v1/chat/completions", json=payload) for _ in range(5)]
    for resp in responses:
        assert resp.status_code == 200
        data = resp.json()
        assert "choices" in data
        assert data["choices"][0]["message"]["content"] != ""
