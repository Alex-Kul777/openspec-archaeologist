"""MCP client — drive an MCP server over the stdio transport (JSON-RPC).

Two roles:

1. **Verification round-trip** (change ``add-mcp-client-and-pg-memory``): connect
   to a server over stdio, list tools and call one — so the protocol round-trip is
   exercised, not just an in-process call::

       openspec-archaeologist-mcp-client                       # list our server's tools
       openspec-archaeologist-mcp-client --call detect_languages --args '{"repo_path":"."}'

2. **Dynamic MCP runtime** (change ``extend-mcp-runtime``, from ``З6 MCP.ipynb``):
   convert MCP tool descriptors to OpenAI function-calling schemas and run a
   tool-loop, optionally aggregating several MCP servers::

       openspec-archaeologist-mcp-client --extra-mcp "npx -y @modelcontextprotocol/server-everything" \\
           --run "list the tools and call one"
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import shlex
import sys
from contextlib import AsyncExitStack
from typing import Any, Callable

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

DEFAULT_ARGS = ["-m", "openspec_archaeologist.mcp_server"]


# ----------------------------------------------------------------- helpers --- #
def _get(obj: Any, key: str, default: Any = None) -> Any:
    """Read ``key`` from a dict or an attribute object (MCP Tool / OpenAI msg)."""
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def mcp_tool_to_openai_chat_tool(tool: Any) -> dict:
    """Convert one MCP tool descriptor to an OpenAI function-calling schema."""
    name = _get(tool, "name") or "tool"
    name = re.sub(r"[^a-zA-Z0-9_]", "_", str(name))[:64] or "tool"
    description = _get(tool, "description") or _get(tool, "title") or ""
    schema = _get(tool, "inputSchema") or {}
    if not isinstance(schema, dict):
        schema = {}
    if "type" not in schema:
        schema = {"type": "object", "properties": dict(schema)}
    return {
        "type": "function",
        "function": {"name": name, "description": description, "parameters": schema},
    }


def mcp_tools_to_openai_chat_tools(tools: Any) -> list[dict]:
    """Convert a list/response of MCP tools to OpenAI schemas (idempotent helper)."""
    items = getattr(tools, "tools", tools)  # accept ListToolsResult or list
    return [mcp_tool_to_openai_chat_tool(t) for t in items]


# ------------------------------------------------------------- core client --- #
class MCPClient:
    """Minimal async MCP client bound to a stdio server.

    Usage::

        async with MCPClient() as client:
            tools = await client.list_tools()
            text = await client.call("detect_languages", {"repo_path": "."})
    """

    def __init__(self, command: str | None = None, args: list[str] | None = None,
                 env: dict | None = None) -> None:
        self.params = StdioServerParameters(
            command=command or sys.executable,
            args=args or list(DEFAULT_ARGS),
            env=env if env is not None else {**os.environ},
        )
        self._stack: AsyncExitStack | None = None
        self.session: ClientSession | None = None

    async def __aenter__(self) -> "MCPClient":
        self._stack = AsyncExitStack()
        read, write = await self._stack.enter_async_context(stdio_client(self.params))
        self.session = await self._stack.enter_async_context(ClientSession(read, write))
        await self.session.initialize()
        return self

    async def __aexit__(self, *exc) -> None:
        if self._stack is not None:
            await self._stack.aclose()
        self._stack = None
        self.session = None

    async def list_tools(self) -> list[str]:
        """Names of the tools advertised by the server."""
        res = await self.session.list_tools()
        return [t.name for t in res.tools]

    async def list_tool_specs(self) -> list[Any]:
        """Full MCP tool descriptors (name/description/inputSchema)."""
        res = await self.session.list_tools()
        return list(res.tools)

    async def call(self, name: str, args: dict) -> str:
        """Call a tool and flatten its text content into one string."""
        res = await self.session.call_tool(name, args)
        return "\n".join(getattr(c, "text", str(c)) for c in res.content)


class MultiServerClient:
    """Aggregate several stdio MCP servers behind one list/call interface.

    On a tool-name collision across servers, the aggregated name is prefixed
    with ``<label>__`` so routing stays unambiguous.
    """

    def __init__(self, servers: list[tuple[str, str, list[str]]]) -> None:
        # servers: list of (label, command, args)
        self._servers = servers
        self._stack: AsyncExitStack | None = None
        self._sessions: dict[str, ClientSession] = {}
        self._route: dict[str, tuple[str, str]] = {}  # agg_name -> (label, real_name)

    async def __aenter__(self) -> "MultiServerClient":
        self._stack = AsyncExitStack()
        for label, command, args in self._servers:
            params = StdioServerParameters(command=command, args=args, env={**os.environ})
            read, write = await self._stack.enter_async_context(stdio_client(params))
            session = await self._stack.enter_async_context(ClientSession(read, write))
            await session.initialize()
            self._sessions[label] = session
        await self._build_routes()
        return self

    async def _build_routes(self) -> None:
        per: dict[str, list[Any]] = {}
        all_names: list[str] = []
        for label, session in self._sessions.items():
            tools = (await session.list_tools()).tools
            per[label] = list(tools)
            all_names.extend(t.name for t in tools)
        dup = {n for n in all_names if all_names.count(n) > 1}
        for label, tools in per.items():
            for t in tools:
                name = f"{label}__{t.name}" if t.name in dup else t.name
                self._route[name] = (label, t.name)

    async def __aexit__(self, *exc) -> None:
        if self._stack is not None:
            await self._stack.aclose()
        self._stack = None
        self._sessions.clear()

    async def list_tools(self) -> list[str]:
        return list(self._route.keys())

    async def list_tool_specs(self) -> list[dict]:
        specs = []
        for agg, (label, real) in self._route.items():
            for t in (await self._sessions[label].list_tools()).tools:
                if t.name == real:
                    specs.append({"name": agg, "description": t.description,
                                  "inputSchema": t.inputSchema})
                    break
        return specs

    async def call(self, name: str, args: dict) -> str:
        label, real = self._route[name]
        res = await self._sessions[label].call_tool(real, args)
        return "\n".join(getattr(c, "text", str(c)) for c in res.content)


class MCPToolRuntime:
    """Provider-agnostic MCP tool-loop (MCP tools → OpenAI schema → call back).

    ``client`` must expose ``async list_tool_specs()`` and ``async call(name, args)``
    (both ``MCPClient`` and ``MultiServerClient`` qualify). ``llm_call`` is injected
    so tests can substitute a fake — no network, deterministic.
    """

    def __init__(self, client: Any) -> None:
        self.client = client

    async def run(self, dialog: list, llm_call: Callable[[list, list], Any],
                  max_turns: int = 8) -> str:
        for _ in range(max_turns):
            specs = await self.client.list_tool_specs()
            tools = mcp_tools_to_openai_chat_tools(specs)
            message = llm_call(dialog, tools)
            dialog.append(message)

            calls = _get(message, "tool_calls") or []
            if not calls:
                return _get(message, "content") or ""
            for call in calls:
                fn = _get(call, "function") or {}
                name = _get(fn, "name")
                raw_args = _get(fn, "arguments") or "{}"
                args = json.loads(raw_args) if isinstance(raw_args, str) else dict(raw_args)
                result = await self.client.call(name, args)
                dialog.append({"role": "tool", "content": str(result),
                               "tool_call_id": _get(call, "id")})
        return _get(dialog[-1], "content") or ""


# ----------------------------------------------------------- sync wrappers --- #
async def _list_tools(client: "MCPClient | None" = None) -> list[str]:
    async with (client or MCPClient()) as c:
        return await c.list_tools()


async def _call(name: str, args: dict, client: "MCPClient | None" = None) -> str:
    async with (client or MCPClient()) as c:
        return await c.call(name, args)


def list_server_tools(timeout: float = 30.0) -> list[str]:
    """Sync helper: tool names of our own stdio server."""
    return asyncio.run(asyncio.wait_for(_list_tools(), timeout))


def call_server_tool(name: str, args: dict, timeout: float = 30.0) -> str:
    """Sync helper: call one tool on our own stdio server."""
    return asyncio.run(asyncio.wait_for(_call(name, args), timeout))


def call_server_tool_argv(argv: list[str], name: str, args: dict,
                          timeout: float = 30.0) -> str:
    """Sync helper: call a tool on an arbitrary stdio server given by argv."""
    client = MCPClient(command=argv[0], args=list(argv[1:]))
    return asyncio.run(asyncio.wait_for(_call(name, args, client), timeout))


# -------------------------------------------------------------------- CLI --- #
def _default_llm_call(model: str | None = None):
    """Build an OpenAI-compatible chat call from project ``Settings``."""
    from openai import OpenAI

    from .config import Settings

    s = Settings.from_env()
    client = OpenAI(api_key=s.api_key, base_url=s.base_url)

    def llm_call(messages: list, tools: list):
        resp = client.chat.completions.create(
            model=model or s.model_strong, messages=messages, tools=tools, temperature=0.0,
        )
        return resp.choices[0].message

    return llm_call


def _parse_extra(extra: list[str]) -> list[tuple[str, str, list[str]]]:
    servers = [("self", sys.executable, list(DEFAULT_ARGS))]
    for i, cmd in enumerate(extra or []):
        parts = shlex.split(cmd)
        if parts:
            servers.append((f"ext{i}", parts[0], parts[1:]))
    return servers


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="openspec-archaeologist-mcp-client", description=__doc__)
    ap.add_argument("--call", default="", help="имя инструмента для вызова")
    ap.add_argument("--args", default="{}", help="JSON-аргументы для --call")
    ap.add_argument("--extra-mcp", action="append", default=[], metavar="CMD",
                    help="доп. stdio MCP-сервер как shell-команда (можно повторять)")
    ap.add_argument("--run", default="", help="задача для агентного tool-loop (нужен LLM-ключ)")
    ap.add_argument("--model", default="", help="переопределить модель для --run")
    a = ap.parse_args(argv)

    if a.run:
        async def _loop():
            servers = _parse_extra(a.extra_mcp)
            async with MultiServerClient(servers) as client:
                runtime = MCPToolRuntime(client)
                dialog = [{"role": "user", "content": a.run}]
                return await runtime.run(dialog, _default_llm_call(a.model or None))

        print(asyncio.run(_loop()))
        return 0

    if a.extra_mcp:
        async def _list_multi():
            async with MultiServerClient(_parse_extra(a.extra_mcp)) as client:
                return await client.list_tools()

        print("MCP-инструменты (агрегированные):", ", ".join(asyncio.run(_list_multi())))
        return 0

    if a.call:
        print(call_server_tool(a.call, json.loads(a.args)))
    else:
        print("MCP-инструменты сервера:", ", ".join(list_server_tools()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
