"""MCP exposure tests (course Занятие 6 alignment)."""
import asyncio
import pathlib

import openspec_archaeologist
from openspec_archaeologist.mcp_server import mcp

REPO = str(pathlib.Path(openspec_archaeologist.__file__).parent)


def test_tools_listed():
    tools = asyncio.run(mcp.list_tools())
    names = {t.name for t in tools}
    assert {"analyze_repo", "read_file", "list_tree", "detect_languages"} <= names


def test_tool_callable_in_process():
    result = asyncio.run(mcp.call_tool("detect_languages", {"repo_path": REPO}))
    content = result[0] if isinstance(result, tuple) else result
    text = getattr(content[0], "text", str(content[0]))
    assert ".py" in text
