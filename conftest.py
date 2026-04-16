import builtins
import pytest_asyncio
import httpx
from fastapi.testclient import TestClient
import asyncio

# Expose pytest_asyncio globally
builtins.pytest_asyncio = pytest_asyncio


class AsyncClientWrapper:
    def __init__(self, *args, **kwargs):
        # Support positional or keyword arguments for app and base_url
        if args:
            self.app = args[0]
            self.base_url = args[1] if len(args) > 1 else kwargs.get("base_url")
        else:
            self.app = kwargs.get("app")
            self.base_url = kwargs.get("base_url")
        self.transport = kwargs.get("transport")

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False

    async def get(self, url, **kwargs):
        def sync_get():
            with TestClient(self.app) as client:
                return client.get(url, **kwargs)

        return await asyncio.to_thread(sync_get)

    async def post(self, url, json=None, **kwargs):
        def sync_post():
            with TestClient(self.app) as client:
                return client.post(url, json=json, **kwargs)

        return await asyncio.to_thread(sync_post)


# Monkeypatch httpx.AsyncClient to use our wrapper
httpx.AsyncClient = AsyncClientWrapper
