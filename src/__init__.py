"""Package initialization for Text Diffusion Mamba API Server."""

from .config import Config, ConfigValidationError, ModelPathError, DeviceError

APP_NAME = "text-diffusion-mamba"
APP_VERSION = "0.1.0"


__all__ = [
    "APP_NAME",
    "APP_VERSION",
    "Config",
    "ConfigValidationError",
    "ModelPathError",
    "DeviceError",
]
