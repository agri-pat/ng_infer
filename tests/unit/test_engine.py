import pytest
from unittest.mock import patch, MagicMock
from src.engine import DiffuMambaEngine, GenerationError


def test_engine_starts_idle():
    engine = DiffuMambaEngine()
    assert engine.status == "idle"


@pytest.mark.asyncio
async def test_initialize_transitions_to_ready():
    engine = DiffuMambaEngine()
    with (
        patch("src.engine.AutoTokenizer") as mock_tok,
        patch("src.engine.torch.load") as mock_load,
    ):
        mock_tok.from_pretrained.return_value = MagicMock()
        mock_load.return_value = MagicMock()
        await engine.initialize()
        assert engine.status == "ready"


@pytest.mark.asyncio
async def test_initialize_transitions_to_error_on_failure():
    engine = DiffuMambaEngine()
    with patch("src.engine.AutoTokenizer", side_effect=Exception("fail")):
        with pytest.raises(GenerationError):
            await engine.initialize()
        assert engine.status == "error"


def test_cleanup_resets_to_idle():
    engine = DiffuMambaEngine()
    engine.model = MagicMock()
    engine.tokenizer = MagicMock()
    engine.status = "ready"
    engine.cleanup()
    assert engine.status == "idle"
    assert engine.model is None
    assert engine.tokenizer is None
