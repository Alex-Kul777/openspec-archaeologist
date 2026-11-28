"""Tests: MCP client ↔ server round-trip over stdio (appendix criterion)."""
from __future__ import annotations

import asyncio

from openspec_archaeologist import mcp_client


def test_stdio_roundtrip_lists_and_calls(tmp_path):
    (tmp_path / "a.py").write_text("x = 1")
    (tmp_path / "b.c").write_text("int x;")

    async def go():
        async with mcp_client.MCPClient() as client:
            tools = await client.list_tools()
            assert {"analyze_repo", "read_file", "list_tree", "detect_languages"} <= set(tools)
            out = await client.call("detect_languages", {"repo_path": str(tmp_path)})
            assert ".py" in out and ".c" in out

    asyncio.run(go())


def test_sync_helper_lists_tools():
    tools = mcp_client.list_server_tools()
    assert "analyze_repo" in tools and "detect_languages" in tools


def test_sync_helper_calls_tool(tmp_path):
    (tmp_path / "x.py").write_text("y = 2")
    out = mcp_client.call_server_tool("detect_languages", {"repo_path": str(tmp_path)})
    assert ".py" in out
