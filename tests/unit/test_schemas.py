import pytest
from src.schemas import (
    Message,
    ChatCompletionRequest,
    ChatCompletionResponse,
    TokenUsage,
    Choice,
)

# ---------- ChatCompletionRequest Tests ----------


def test_valid_chat_completion_request():
    req = ChatCompletionRequest(
        model="gpt-3.5-turbo",
        messages=[Message(role="user", content="Hello")],
        temperature=0.5,
        max_tokens=100,
    )
    assert req.model == "gpt-3.5-turbo"


def test_invalid_role_in_message():
    with pytest.raises(ValueError):
        Message(role="invalid", content="test")


def test_empty_messages_rejected():
    with pytest.raises(ValueError):
        ChatCompletionRequest(model="test", messages=[])


def test_temperature_out_of_range():
    with pytest.raises(ValueError):
        ChatCompletionRequest(
            model="test",
            messages=[Message(role="user", content="Hi")],
            temperature=-0.1,
        )
    with pytest.raises(ValueError):
        ChatCompletionRequest(
            model="test",
            messages=[Message(role="user", content="Hi")],
            temperature=2.5,
        )


def test_max_tokens_out_of_range():
    with pytest.raises(ValueError):
        ChatCompletionRequest(
            model="test",
            messages=[Message(role="user", content="Hi")],
            max_tokens=0,
        )
    with pytest.raises(ValueError):
        ChatCompletionRequest(
            model="test",
            messages=[Message(role="user", content="Hi")],
            max_tokens=5000,
        )


def test_empty_model_name():
    with pytest.raises(ValueError):
        ChatCompletionRequest(model="", messages=[Message(role="user", content="Hi")])


# ---------- ChatCompletionResponse Tests ----------


def test_valid_chat_completion_response():
    usage = TokenUsage(prompt_tokens=10, completion_tokens=20, total_tokens=30)
    choice = Choice(
        index=0, message=Message(role="assistant", content="Done"), finish_reason="stop"
    )
    resp = ChatCompletionResponse(
        id="test-id",
        object="chat.completion",
        created=1234567890,
        model="gpt-3.5-turbo",
        choices=[choice],
        usage=usage,
    )
    assert resp.id == "test-id"


def test_invalid_finish_reason():
    with pytest.raises(ValueError):
        Choice(
            index=0,
            message=Message(role="assistant", content="Done"),
            finish_reason="invalid",
        )


def test_empty_choices_rejected():
    usage = TokenUsage(prompt_tokens=10, completion_tokens=20, total_tokens=30)
    with pytest.raises(ValueError):
        ChatCompletionResponse(
            id="test-id",
            object="chat.completion",
            created=1234567890,
            model="gpt-3.5-turbo",
            choices=[],
            usage=usage,
        )


def test_empty_content_rejected():
    usage = TokenUsage(prompt_tokens=10, completion_tokens=20, total_tokens=30)
    with pytest.raises(ValueError):
        Choice(
            index=0, message=Message(role="assistant", content=""), finish_reason="stop"
        )


def test_token_usage_computed_total():
    usage = TokenUsage(prompt_tokens=5, completion_tokens=7, total_tokens=0)
    # Assuming total_tokens is computed automatically in the model
    assert usage.total_tokens == 12
