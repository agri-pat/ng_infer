import pytest

from fastapi.testclient import TestClient

# Assuming the FastAPI app is defined in src.main as "app"
try:
    from src.main import app
except ImportError:
    # Placeholder for the FastAPI app; will be implemented later
    from fastapi import FastAPI

    app = FastAPI()

API_URL = "/v1/chat/completions"


@pytest.fixture
def client():
    with TestClient(app=app) as client:
        yield client


def test_valid_request_returns_openai_response(client):
    payload = {
        "model": "test-model",
        "messages": [{"role": "user", "content": "Hello"}],
        "temperature": 0.5,
        "max_tokens": 50,
    }
    response = client.post(API_URL, json=payload)
    assert response.status_code == 200
    data = response.json()
    # Validate OpenAI response structure
    for field in ["id", "object", "created", "model", "choices", "usage"]:
        assert field in data
    assert isinstance(data["choices"], list) and len(data["choices"]) > 0
    assert isinstance(data["usage"], dict)


def test_invalid_empty_messages(client):
    payload = {
        "model": "test-model",
        "messages": [],
        "temperature": 0.5,
        "max_tokens": 50,
    }
    response = client.post(API_URL, json=payload)
    assert response.status_code == 400


def test_invalid_role(client):
    payload = {
        "model": "test-model",
        "messages": [{"role": "invalid", "content": "Hello"}],
        "temperature": 0.5,
        "max_tokens": 50,
    }
    response = client.post(API_URL, json=payload)
    assert response.status_code == 400


def test_temperature_out_of_range(client):
    payload = {
        "model": "test-model",
        "messages": [{"role": "user", "content": "Hello"}],
        "temperature": 3.0,
        "max_tokens": 50,
    }
    response = client.post(API_URL, json=payload)
    assert response.status_code == 400
