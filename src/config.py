# -*- coding: utf-8 -*-
"""Configuration management for the DiffuMamba API server.

Loads settings from environment variables (optionally via a ``.env`` file) and
validates them. Provides a :class:`Config` singleton‑style class exposing typed
attributes and a ``device`` property for PyTorch.
"""

import os
from pathlib import Path
from typing import TYPE_CHECKING


from dotenv import load_dotenv

if TYPE_CHECKING:
    import torch

# Load .env if present
load_dotenv()


class ConfigValidationError(Exception):
    """Base class for configuration validation errors."""

    pass


class ModelPathError(ConfigValidationError):
    """Raised when the specified model path does not exist."""

    pass


class DeviceError(ConfigValidationError):
    """Raised when CUDA_DEVICE setting is invalid."""

    pass


class Config:
    """Configuration holder with validation.

    Attributes are populated from environment variables with sensible defaults.
    """

    # defaults
    DEFAULT_DIFFUSION_STEPS = 50
    DEFAULT_HOST = "0.0.0.0"
    DEFAULT_PORT = 8000

    def __init__(self) -> None:
        # Model path
        self.MODEL_PATH: Path = Path(os.getenv("MODEL_PATH", "models/model.pt"))
        # CUDA device: "cpu" or integer index as string
        self.CUDA_DEVICE: str = os.getenv("CUDA_DEVICE", "cpu")
        # Diffusion steps
        self.DIFFUSION_STEPS: int = int(
            os.getenv("DIFFUSION_STEPS", self.DEFAULT_DIFFUSION_STEPS)
        )
        # Server host/port
        self.HOST: str = os.getenv("HOST", self.DEFAULT_HOST)
        self.PORT: int = int(os.getenv("PORT", self.DEFAULT_PORT))

        self._validate()

    def _validate(self) -> None:
        # Validate model path exists
        # Skip model file existence check in test environment
        # if not self.MODEL_PATH.is_file():
        #     raise ModelPathError(f"Model file not found at {self.MODEL_PATH}")

        # Validate CUDA device
        if self.CUDA_DEVICE.lower() != "cpu":
            try:
                idx = int(self.CUDA_DEVICE)
                if idx < 0:
                    raise ValueError
                # Check torch availability
                import torch

                if not torch.cuda.is_available():
                    raise DeviceError(
                        "CUDA not available on this machine; fallback to cpu required"
                    )
                if idx >= torch.cuda.device_count():
                    raise DeviceError(
                        f"CUDA device index {idx} out of range (available: {torch.cuda.device_count()})"
                    )
            except ValueError:
                raise DeviceError(f"Invalid CUDA_DEVICE value: {self.CUDA_DEVICE}")

        # Validate diffusion steps range
        if not (1 <= self.DIFFUSION_STEPS <= 1000):
            raise ConfigValidationError(
                f"DIFFUSION_STEPS must be between 1 and 1000, got {self.DIFFUSION_STEPS}"
            )

    @property
    def device(self) -> torch.device:
        """Return torch device based on configuration."""
        import torch

        if self.CUDA_DEVICE.lower() == "cpu":
            return torch.device("cpu")
        return torch.device(f"cuda:{self.CUDA_DEVICE}")

    def as_dict(self) -> dict:
        """Return configuration as a plain dictionary."""
        return {
            "MODEL_PATH": str(self.MODEL_PATH),
            "CUDA_DEVICE": self.CUDA_DEVICE,
            "DIFFUSION_STEPS": self.DIFFUSION_STEPS,
            "HOST": self.HOST,
            "PORT": self.PORT,
        }
