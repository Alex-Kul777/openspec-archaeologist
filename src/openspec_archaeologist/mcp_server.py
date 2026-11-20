"""MCP server: crew tools exposed to external hosts (course Занятие 6, ADR-014).

Runs the Model Context Protocol over stdio so any external MCP host (Claude
Desktop, IDE agents, other crews) can call the archaeologist's tools without
importing the package:

    python -m openspec_archaeologist.mcp_server

Exposed tools mirror src/openspec_archaeologist/tools.py (no LLM, no network):
analyze_repo, read_file, list_tree, detect_languages. RAG search stays
in-process because CodeIndex needs the embedding API key of the crew host.
"""
from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from . import tools

mcp = FastMCP("openspec-archaeologist")


@mcp.tool()
def analyze_repo(repo_path: str) -> dict:
    """Scan a repository: OpenSpec presence, spec domains, SHALL/scenario counts."""
    return tools.analyze_repo(repo_path).model_dump()


@mcp.tool()
def read_file(repo_path: str, rel_path: str, max_chars: int = 20000) -> str:
    """Read one text file inside the repository (bounded, traversal-safe)."""
    return tools.read_file(repo_path, rel_path, max_chars)


@mcp.tool()
def list_tree(repo_path: str, max_files: int = 4000) -> list[str]:
    """Relative paths of all files under the repository (bounded)."""
    return tools.list_tree(repo_path, max_files)


@mcp.tool()
def detect_languages(repo_path: str) -> dict:
    """Count files per extension."""
    return tools.detect_languages(repo_path)


def main() -> None:
    """Entry point: serve MCP over stdio."""
    mcp.run()


if __name__ == "__main__":
    main()
