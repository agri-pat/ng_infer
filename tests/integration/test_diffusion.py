import pytest
import pytest_asyncio
from httpx import AsyncClient
from unittest import mock

# Assuming the FastAPI app is defined in src.main as "app"
try:
    from src.main import app
except ImportError:
    from fastapi import FastAPI

    app = FastAPI()

API_URL = "/v1/chat/completions"


@pytest_asyncio.fixture
async def client():
    async with AsyncClient(app=app, base_url="http://testserver") as ac:
        yield ac


# Mock the diffusion engine's generate function
class DummyDiffusionEngine:
    async def generate(self, request):
        # Simulate diffusion steps called
        return {
            "id": "test-id",
            "object": "chat.completion",
            "created": 1234567890,
            "model": request["model"],
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": "Generated text"},
                    "finish_reason": "stop",
                }
            ],
            "usage": {"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30},
        }


@pytest.mark.asyncio
async def test_end_to_end_generation_flow(client, monkeypatch):
    # Patch the engine used by the endpoint
    dummy_engine = DummyDiffusionEngine()
    monkeypatch.setattr("src.engine.diffusion_engine", dummy_engine, raising=False)

    payload = {
        "model": "test-model",
        "messages": [{"role": "user", "content": "Hello"}],
        "temperature": 0.7,
        "max_tokens": 100,
    }
    response = await client.post(API_URL, json=payload)
    assert response.status_code == 200
    data = response.json()
    # Verify response matches OpenAI spec
    for field in ["id", "object", "created", "model", "choices", "usage"]:
        assert field in data
    # Ensure diffusion steps were called (by checking dummy output)
    assert data["choices"][0]["message"]["content"] == "Generated text"
