"""Tests: long-term memory as an MCP service (change extend-mcp-runtime, C).

All offline: the memory server uses the file store (MEMORY_DIR in a tmp dir).
"""
from __future__ import annotations

import asyncio
import sys

from openspec_archaeologist import mcp_client, memory


def test_memory_server_lists_tools():
    from openspec_archaeologist.mcp_memory_server import mcp

    names = {t.name for t in asyncio.run(mcp.list_tools())}
    assert {"mem_save", "mem_load", "mem_list"} <= names


def test_stdio_roundtrip(tmp_path):
    env = {**__import__("os").environ, "MEMORY_DIR": str(tmp_path),
           "DATABASE_URL": "", "POSTGRES_DSN": ""}

    async def go():
        async with mcp_client.MCPClient(
            command=sys.executable,
            args=["-m", "openspec_archaeologist.mcp_memory_server"],
            env=env,
        ) as client:
            assert "mem_save" in await client.list_tools()
            await client.call("mem_save", {"repo": "demo", "note": "fidelity 0.9"})
            text = await client.call("mem_load", {"repo": "demo"})
            return text

    out = asyncio.run(go())
    assert "fidelity 0.9" in out


def test_remember_recall_dispatch_via_mcp(tmp_path, monkeypatch):
    monkeypatch.setenv("MEMORY_DIR", str(tmp_path))
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("POSTGRES_DSN", raising=False)
    monkeypatch.setenv(
        "MEMORY_MCP_CMD", f"{sys.executable} -m openspec_archaeologist.mcp_memory_server"
    )
    assert memory.memory_mcp_cmd() is not None

    memory.remember("svc", "заметка через MCP")
    assert "заметка через MCP" in memory.recall("svc")
    # and the file store actually holds it (server wrote to MEMORY_DIR)
    assert any(p.name.startswith("svc") for p in tmp_path.glob("*.md"))


def test_remember_recall_fall_back_without_mcp(tmp_path, monkeypatch):
    monkeypatch.setattr(memory, "MEMORY_DIR", tmp_path)
    monkeypatch.delenv("MEMORY_MCP_CMD", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("POSTGRES_DSN", raising=False)

    memory.remember("svc2", "локальная заметка")
    assert "локальная заметка" in memory.recall("svc2")
    assert "svc2" in memory.store_list()
