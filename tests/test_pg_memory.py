"""Tests: long-term memory on PostgreSQL (change ``add-mcp-client-and-pg-memory``).

Postgres-backed tests run only when ``TEST_DATABASE_URL`` is set (CI has no DB,
so they skip there; the file-store path and DSN parsing are always tested).
"""
from __future__ import annotations

import os

import pytest

from openspec_archaeologist import memory

DSN = os.environ.get("TEST_DATABASE_URL")
pg = pytest.mark.skipif(not DSN, reason="TEST_DATABASE_URL not set")


def test_postgres_dsn_env(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgres://u:p@h:5432/db")
    assert memory.postgres_dsn() == "postgres://u:p@h:5432/db"
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("POSTGRES_DSN", raising=False)
    assert memory.postgres_dsn() is None


def test_remember_falls_back_to_file_without_dsn(monkeypatch, tmp_path):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("POSTGRES_DSN", raising=False)
    monkeypatch.setattr(memory, "MEMORY_DIR", tmp_path)
    target = memory.remember("repo-x", "наблюдение в файл")
    assert target.endswith(".md")
    assert "наблюдение в файл" in memory.recall("repo-x")


@pg
def test_pg_roundtrip():
    repo = "test-repo-pg"
    memory.pg_save_observation(repo, "наблюдение 1", dsn=DSN)
    memory.pg_save_observation(repo, "наблюдение 2", dsn=DSN)
    out = memory.pg_load_observations(repo, dsn=DSN)
    assert "наблюдение 1" in out and "наблюдение 2" in out


@pg
def test_pg_refuses_secret():
    with pytest.raises(ValueError):
        memory.pg_save_observation("test-repo-pg", "my api_key=secret", dsn=DSN)


@pg
def test_remember_uses_db_when_dsn(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", DSN)
    assert memory.remember("test-repo-pg", "через диспетчер").startswith("postgres:")
    assert "через диспетчер" in memory.recall("test-repo-pg")
