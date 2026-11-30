"""MCP exposure tests (course Занятие 6 + change extend-mcp-runtime, A)."""
import asyncio
import json
import pathlib

import openspec_archaeologist
from openspec_archaeologist import mcp_server
from openspec_archaeologist.mcp_server import mcp

REPO = str(pathlib.Path(openspec_archaeologist.__file__).parent)

EXPECTED = {"analyze_repo", "read_file", "list_tree", "detect_languages",
            "search_code", "run_analysis", "read_report"}


def test_tools_listed():
    tools = asyncio.run(mcp.list_tools())
    names = {t.name for t in tools}
    assert EXPECTED <= names


def test_tool_callable_in_process():
    result = asyncio.run(mcp.call_tool("detect_languages", {"repo_path": REPO}))
    content = result[0] if isinstance(result, tuple) else result
    text = getattr(content[0], "text", str(content[0]))
    assert ".py" in text


def test_latest_report_and_resource(tmp_path, monkeypatch):
    oldest = tmp_path / "run-1.json"
    newest = tmp_path / "run-2.json"
    oldest.write_text(json.dumps({"ok": False}), encoding="utf-8")
    newest.write_text(json.dumps({"ok": True, "fidelity": 0.9}), encoding="utf-8")
    # make ordering deterministic regardless of mtime resolution
    import os
    os.utime(oldest, (1, 1))
    os.utime(newest, (2, 2))

    assert mcp_server._latest_report(tmp_path) == str(newest.resolve())
    monkeypatch.setenv("OA_REPORTS_DIR", str(tmp_path))
    text = mcp_server.last_report()
    assert '"fidelity": 0.9' in text


def test_read_report_restricted_to_reports_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("OA_REPORTS_DIR", str(tmp_path))
    inside = tmp_path / "r.json"
    inside.write_text('{"x": 1}', encoding="utf-8")
    assert mcp_server.read_report(str(inside)) == '{"x": 1}'

    outside = tmp_path.parent / "secret.json"
    outside.write_text("{}", encoding="utf-8")
    try:
        mcp_server.read_report(str(outside))
    except ValueError:
        return
    raise AssertionError("read_report must reject paths outside OA_REPORTS_DIR")
