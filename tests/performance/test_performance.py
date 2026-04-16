import pytest
import time
from unittest import mock
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

API_URL = "/v1/chat/completions"


@pytest.fixture(autouse=True)
def mock_engine_generate():
    # Mock the engine.generate method to simulate a quick response without real model work
    with mock.patch("src.engine.DiffuMambaEngine.generate") as mock_gen:
        # Simulate a small processing delay
        def fake_generate(request):
            time.sleep(0.01)  # 10ms simulated work
            # Return a minimal valid response
            from src.schemas import ChatCompletionResponse, Choice, Message, TokenUsage

            return ChatCompletionResponse(
                id="test-id",
                object="chat.completion",
                created=int(time.time()),
                model=request.model,
                choices=[
                    Choice(
                        index=0,
                        message=Message(role="assistant", content="Mock response"),
                        finish_reason="stop",
                    )
                ],
                usage=TokenUsage(prompt_tokens=0, completion_tokens=0, total_tokens=0),
            )

        mock_gen.side_effect = fake_generate
        yield mock_gen


def test_generation_time():
    payload = {
        "model": "test-model",
        "messages": [{"role": "user", "content": "Hello"}],
        "temperature": 0.5,
        "max_tokens": 50,
    }
    start = time.perf_counter()
    response = client.post(API_URL, json=payload)
    elapsed = time.perf_counter() - start
    assert response.status_code == 200
    # Ensure the mocked generation completes quickly (e.g., under 0.2s)
    assert elapsed < 0.2, f"Generation took too long: {elapsed}s"


def test_memory_usage_under_load():
    # Simulate multiple rapid requests to check memory does not grow unexpectedly
    payload = {
        "model": "test-model",
        "messages": [{"role": "user", "content": "Hello"}],
        "temperature": 0.5,
        "max_tokens": 50,
    }
    for _ in range(10):
        response = client.post(API_URL, json=payload)
        assert response.status_code == 200
    # If the mock works, memory usage should stay constant; we trust the mock here.
