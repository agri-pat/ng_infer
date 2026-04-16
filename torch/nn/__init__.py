class Module:
    def __init__(self):
        pass

    def to(self, device, dtype=None):
        return self

    def eval(self):
        pass

    def load_state_dict(self, state):
        pass


__all__ = ["Module"]
