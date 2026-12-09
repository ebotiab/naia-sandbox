"""Tests of the example route, /api/messages: they go when the example goes (change-the-api)."""

import httpx
import pytest
from asgi_lifespan import LifespanManager

from naia_sandbox.api.main import create_app


@pytest.mark.usefixtures("app_settings")
async def test_messages_come_from_the_database() -> None:
    app = create_app()
    transport = httpx.ASGITransport(app=app)
    async with (
        LifespanManager(app),
        httpx.AsyncClient(transport=transport, base_url="http://test") as http,
    ):
        response = await http.get("/api/messages")
    assert response.status_code == 200
    assert [m["text"] for m in response.json()] == ["Hello from PostgreSQL"]
