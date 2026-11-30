"""Tests: dynamic MCP runtime (change extend-mcp-runtime, B) — offline.

Covers the pure schema converter and the tool-loop with an injected fake LLM,
plus multi-server aggregation against two real stdio servers (file-store memory,
no network).
"""
from __future__ import annotations

import asyncio
import sys
from types import SimpleNamespace

from openspec_archaeologist import mcp_client


# ------------------------------------------------------------- converters --- #
def _obj(name, desc, schema):
    return SimpleNamespace(name=name, description=desc, inputSchema=schema)


def test_converter_from_object():
    tool = _obj("db_get_tables", "list tables", {"type": "object", "properties": {}})
    out = mcp_client.mcp_tool_to_openai_chat_tool(tool)
    assert out["type"] == "function"
    assert out["function"]["name"] == "db_get_tables"
    assert out["function"]["parameters"]["type"] == "object"


def test_converter_from_dict_and_bare_props():
    # inputSchema without an explicit type → wrapped as object properties.
    out = mcp_client.mcp_tool_to_openai_chat_tool(
        {"name": "weird-name!", "description": "x", "inputSchema": {"q": {"type": "string"}}}
    )
    assert out["function"]["name"] == "weird_name_"  # sanitized
    assert out["function"]["parameters"]["type"] == "object"
    assert "q" in out["function"]["parameters"]["properties"]


def test_converter_accepts_list_tools_result():
    class Res:
        tools = [_obj("a", "", {}), _obj("b", "", {})]

    out = mcp_client.mcp_tools_to_openai_chat_tools(Res())
    assert [t["function"]["name"] for t in out] == ["a", "b"]


# --------------------------------------------------------------- tool-loop --- #
class _FakeClient:
    def __init__(self):
        self.calls: list[tuple[str, dict]] = []

    async def list_tool_specs(self):
        return [{"name": "detect_languages", "description": "x",
                 "inputSchema": {"type": "object", "properties": {"repo_path": {"type": "string"}}}}]

    async def call(self, name, args):
        self.calls.append((name, args))
        return "RESULT-42"


def _msg(content, tool_calls=None):
    return SimpleNamespace(content=content, tool_calls=tool_calls or [])


def _call(name, arguments, cid="c1"):
    return SimpleNamespace(function=SimpleNamespace(name=name, arguments=arguments), id=cid)


def test_runtime_tool_loop_calls_server_and_returns_content():
    client = _FakeClient()
    runtime = mcp_client.MCPToolRuntime(client)
    dialog = [{"role": "user", "content": "how many?"}]
    seen = {"n": 0}

    def llm_call(messages, tools):
        seen["n"] += 1
        assert tools and tools[0]["function"]["name"] == "detect_languages"
        if seen["n"] == 1:
            return _msg("", [_call("detect_languages", '{"repo_path": "."}')])
        return _msg("готово: RESULT-42", [])

    out = asyncio.run(runtime.run(dialog, llm_call))
    assert out == "готово: RESULT-42"
    assert client.calls == [("detect_languages", {"repo_path": "."})]
    # a tool-role message was appended for the second LLM turn
    assert any(m.get("role") == "tool" and m.get("content") == "RESULT-42"
               for m in dialog if isinstance(m, dict))


# --------------------------------------------------------- multi-server ----- #
def test_multi_server_aggregates_disjoint_tools():
    servers = [
        ("crew", sys.executable, ["-m", "openspec_archaeologist.mcp_server"]),
        ("mem", sys.executable, ["-m", "openspec_archaeologist.mcp_memory_server"]),
    ]

    async def go():
        async with mcp_client.MultiServerClient(servers) as client:
            names = await client.list_tools()
            assert "analyze_repo" in names and "mem_save" in names
            # no collision between disjoint servers → names are unprefixed
            assert not any("__" in n for n in names)

    asyncio.run(go())
