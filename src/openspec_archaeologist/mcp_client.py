"""MCP client — drive an MCP server over the stdio transport (JSON-RPC).

The crew already *exposes* its tools via an MCP server (``mcp_server.py``). This
module adds the missing half of the appendix criterion «MCP (клиент + сервер)»:
a real MCP **client** that connects to a server over stdio, lists tools and calls
one — so the protocol round-trip is exercised, not just an in-process call.

    openspec-archaeologist-mcp-client                       # list our server's tools
    openspec-archaeologist-mcp-client --call detect_languages --args '{"repo_path":"."}'
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from contextlib import AsyncExitStack

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

DEFAULT_ARGS = ["-m", "openspec_archaeologist.mcp_server"]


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

    async def call(self, name: str, args: dict) -> str:
        """Call a tool and flatten its text content into one string."""
        res = await self.session.call_tool(name, args)
        return "\n".join(getattr(c, "text", str(c)) for c in res.content)


async def _list_tools() -> list[str]:
    async with MCPClient() as client:
        return await client.list_tools()


async def _call(name: str, args: dict) -> str:
    async with MCPClient() as client:
        return await client.call(name, args)


def list_server_tools(timeout: float = 30.0) -> list[str]:
    """Sync helper: tool names of our own stdio server."""
    return asyncio.run(asyncio.wait_for(_list_tools(), timeout))


def call_server_tool(name: str, args: dict, timeout: float = 30.0) -> str:
    """Sync helper: call one tool on our own stdio server."""
    return asyncio.run(asyncio.wait_for(_call(name, args), timeout))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="openspec-archaeologist-mcp-client", description=__doc__)
    ap.add_argument("--call", default="", help="имя инструмента для вызова")
    ap.add_argument("--args", default="{}", help="JSON-аргументы для --call")
    a = ap.parse_args(argv)
    if a.call:
        print(call_server_tool(a.call, json.loads(a.args)))
    else:
        print("MCP-инструменты сервера:", ", ".join(list_server_tools()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
