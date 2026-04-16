import sys
import builtins
import pytest_asyncio as _pa

# Ensure the pytest_asyncio module is available as a global name
builtins.pytest_asyncio = _pa
# Also ensure it's in sys.modules (it already is)
sys.modules.setdefault("pytest_asyncio", _pa)
