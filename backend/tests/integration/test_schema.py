"""Needs Docker. Starts a throwaway pgvector Postgres and runs the migration."""

import pytest

pytestmark = pytest.mark.integration

tc_postgres = pytest.importorskip("testcontainers.postgres")


@pytest.fixture(scope="module")
def pg_url():
    with tc_postgres.PostgresContainer("pgvector/pgvector:pg16", driver="psycopg") as pg:
        yield pg.get_connection_url()


def test_migration_creates_tables_and_indexes(pg_url, monkeypatch):
    from alembic import command
    from alembic.config import Config
    from sqlalchemy import create_engine, inspect

    from app.core.config import get_settings

    monkeypatch.setenv("DATABASE_URL", pg_url)
    get_settings.cache_clear()
    command.upgrade(Config("alembic.ini"), "head")

    insp = inspect(create_engine(pg_url))
    expected = {"knowledge_bases", "documents", "chunks", "rag_configs", "queries", "api_keys"}
    assert expected <= set(insp.get_table_names())
    assert "chunks_embedding_hnsw" in {i["name"] for i in insp.get_indexes("chunks")}
