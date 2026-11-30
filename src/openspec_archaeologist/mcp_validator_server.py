"""MCP validator service — the Validator as an independent service (change D).

Exposes the Validator's judging over MCP/stdio so the SpecAuthor can call it as
a *separate process* (real inter-process A2A, not in-process):

    python -m openspec_archaeologist.mcp_validator_server

Tool ``validate_critique`` runs the same judge as ``crew.validator``. For offline
use (and as a graceful fallback) set ``VALIDATOR_DETERMINISTIC=1`` to use the
deterministic no-LLM heuristic instead of the LLM judge.
"""
from __future__ import annotations

import os

from mcp.server.fastmcp import FastMCP

from .crew import validator as V
from .models import Reconstruction, SpecDraft

mcp = FastMCP("openspec-validator")


def _recon(specs: list[dict]) -> Reconstruction:
    return Reconstruction(specs=[SpecDraft(**s) for s in specs], summary="")


@mcp.tool()
def validate_critique(specs: list[dict], contexts: str = "") -> dict:
    """Judge reconstructed specs and return a Critique (fidelity/coverage/issues)."""
    recon = _recon(specs)
    if os.environ.get("VALIDATOR_DETERMINISTIC", "") == "1":
        return V.heuristic_critique(recon).model_dump()
    return V.judge(recon, contexts=contexts).model_dump()


@mcp.tool()
def whoami() -> dict:
    """Service identity — proves the call reached the external validator process."""
    return {"role": "validator", "transport": "mcp", "pid": os.getpid(),
            "deterministic": os.environ.get("VALIDATOR_DETERMINISTIC", "") == "1"}


def main() -> None:
    """Entry point: serve the validator MCP over stdio."""
    mcp.run()


if __name__ == "__main__":
    main()
