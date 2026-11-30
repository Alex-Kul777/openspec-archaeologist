"""MCP memory server — long-term memory as an external MCP service (change C).

Exposes the archaeologist's long-term observation store over MCP/stdio so the
crew (or any host) can use memory as a *service*, not in-process:

    python -m openspec_archaeologist.mcp_memory_server

Backing store is the same as ``memory.store_save``/``store_load`` (Postgres when
``DATABASE_URL``/``POSTGRES_DSN`` is set, otherwise the file store under
``MEMORY_DIR``). Tools call the *store* directly (never ``remember``/``recall``)
to avoid recursion through the MCP dispatcher.
"""
from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from . import memory

mcp = FastMCP("openspec-memory")


@mcp.tool()
def mem_save(repo: str, note: str) -> str:
    """Append a long-term observation about ``repo`` to the store."""
    return memory.store_save(repo, note)


@mcp.tool()
def mem_load(repo: str, limit: int = 50) -> str:
    """Read back long-term observations for ``repo`` (oldest first)."""
    return memory.store_load(repo)


@mcp.tool()
def mem_list() -> list[str]:
    """Distinct repo identifiers present in the store."""
    return memory.store_list()


def main() -> None:
    """Entry point: serve the memory MCP over stdio."""
    mcp.run()


if __name__ == "__main__":
    main()
