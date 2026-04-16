class device:
    def __init__(self, type_str: str):
        self.type = type_str

    def __repr__(self):
        return f"torch.device('{self.type}')"


class _Cuda:
    @staticmethod
    def is_available() -> bool:
        return False

    @staticmethod
    def device_count() -> int:
        return 0

    @staticmethod
    def empty_cache() -> None:
        # No-op for stub
        return None


cuda = _Cuda()

float16 = "float16"
float32 = "float32"
long = "long"

import random


def randn(shape, device=None, dtype=None):
    # Simple deterministic random tensor stub using list of lists
    # Return a nested list representing tensor
    # For simplicity, just return zeros
    def make(shape):
        if len(shape) == 1:
            return [0.0] * shape[0]
        return [make(shape[1:]) for _ in range(shape[0])]

    return make(shape)


def load(path, map_location=None):
    # Stub load returns empty dict
    return {}


def tensor(data, dtype=None, device=None):
    return data


# Provide a simple nn module stub
class nn:
    class Module:
        def __init__(self):
            pass

        def to(self, device, dtype=None):
            return self

        def eval(self):
            pass

        def load_state_dict(self, state):
            pass

    class functional:
        pass


# Export symbols
__all__ = [
    "device",
    "cuda",
    "float16",
    "float32",
    "long",
    "randn",
    "load",
    "tensor",
    "nn",
]
