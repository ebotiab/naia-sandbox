"""Integration tests against PostgreSQL: the migration runner, the query helpers, the pool."""

import asyncio
from pathlib import Path
from unittest.mock import AsyncMock

import asyncpg
import httpx
import pytest
from asgi_lifespan import LifespanManager

from naia_sandbox.api.deps import ConnectionDep
from naia_sandbox.api.main import create_app
from naia_sandbox.db.migrate import (
    MigrationError,
    list_migrations,
    migrate,
)
from naia_sandbox.db.pool import (
    connect,
    fetch_one,
    fetch_value,
)

from .conftest import reset_test_schema


async def test_reset_requires_the_database_marker() -> None:
    conn = AsyncMock(spec=asyncpg.Connection)
    conn.fetchval.return_value = False
    with pytest.raises(pytest.fail.Exception, match="not marked"):
        await reset_test_schema(conn, "other_test")
    conn.execute.assert_not_awaited()


async def test_migrate_applies_everything_once(db_conn: asyncpg.Connection) -> None:
    versions = [m.version for m in list_migrations()]
    assert await migrate(db_conn) == versions
    assert await migrate(db_conn) == []
    assert await db_conn.fetchval("SELECT count(*) FROM schema_migrations") == len(versions)


async def test_concurrent_runners_apply_each_migration_once(db_url: str) -> None:
    async def run() -> list[str]:
        async with connect(db_url) as conn:
            return await migrate(conn)

    results = await asyncio.gather(run(), run(), run())
    applied = [version for result in results for version in result]
    assert sorted(applied) == [m.version for m in list_migrations()]


async def test_a_changed_migration_is_rejected(db_conn: asyncpg.Connection, tmp_path: Path) -> None:
    migration = tmp_path / "0001_example.sql"
    migration.write_text("CREATE TABLE example (id int);", encoding="utf-8")
    assert await migrate(db_conn, tmp_path) == ["0001_example"]
    migration.write_text("CREATE TABLE example (id bigint);", encoding="utf-8")
    with pytest.raises(MigrationError, match="0001_example"):
        await migrate(db_conn, tmp_path)


async def test_fetch_one_returns_the_row_or_raises(db_conn: asyncpg.Connection) -> None:
    row = await fetch_one(db_conn, "SELECT 1 AS one, $1::text AS text", "a")
    assert dict(row) == {"one": 1, "text": "a"}
    with pytest.raises(LookupError, match="no row"):
        await fetch_one(db_conn, "SELECT 1 WHERE false")


async def test_fetch_value_checks_the_type(db_conn: asyncpg.Connection) -> None:
    assert await fetch_value(db_conn, int, "SELECT $1::int + 1", 41) == 42
    with pytest.raises(TypeError, match="Expected int, got NoneType"):
        await fetch_value(db_conn, int, "SELECT NULL::int")


@pytest.mark.usefixtures("app_settings")
async def test_a_route_gets_a_connection_from_the_pool() -> None:
    app = create_app()

    @app.get("/api/test/database")
    async def database(conn: ConnectionDep) -> dict[str, int]:
        return {"answer": await fetch_value(conn, int, "SELECT 41 + 1")}

    async with (
        LifespanManager(app),
        httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as http,
    ):
        response = await http.get("/api/test/database")
    assert response.json() == {"answer": 42}
