"""Tests: A2A over MCP transport (change ``mcp-a2a-transport``, D) — offline.

Exercises the deterministic judge, the validator node with in-process vs MCP
dispatch (dispatch stubbed / real stdio service), and the fallback path.
"""
from __future__ import annotations

import asyncio
import json
import sys

import openspec_archaeologist.mcp_client as mc
from openspec_archaeologist.crew import validator as V
from openspec_archaeologist.models import Critique, Reconstruction, Requirement, SpecDraft


def _recon() -> Reconstruction:
    return Reconstruction(specs=[
        SpecDraft(domain="calc", purpose="p", requirements=[
            Requirement(name="add", text="System SHALL add numbers", evidence=["src/calc.py"]),
            Requirement(name="sub", text="System subtracts", evidence=[]),  # no SHALL, no evidence
        ]),
    ])


def _state(recon):
    return {"reconstruction": recon, "_index": None, "cycles": 0, "max_cycles": 2,
            "log": [], "a2a": [], "scratch": ""}


# ------------------------------------------------------------- heuristic ----- #
def test_heuristic_critique_deterministic():
    c = V.heuristic_critique(_recon())
    assert c.fidelity_score == 0.5           # 1 of 2 requirements backed by evidence
    assert c.coverage_score == 0.2           # 1 domain / 5
    assert c.ok is False
    assert any(i.kind == "malformed" for i in c.issues)


# --------------------------------------------------------------- inproc ------ #
def test_validate_inproc_default(monkeypatch):
    monkeypatch.delenv("A2A_TRANSPORT", raising=False)
    fake = Critique(ok=True, fidelity_score=1.0, coverage_score=1.0, issues=[], summary="fake")
    monkeypatch.setattr(V.llm, "structured", lambda system, user, schema: fake)

    out = V.validate(_state(_recon()))
    assert out["critique"].ok is True and out["cycles"] == 1
    assert out["a2a"][-1]["payload"]["via"] == "inproc"


# ------------------------------------------------------------ mcp dispatch --- #
def test_validate_via_mcp_dispatch(monkeypatch):
    monkeypatch.setenv("A2A_TRANSPORT", "mcp")
    payload = Critique(ok=False, fidelity_score=0.3, coverage_score=0.4,
                       issues=[], summary="from service").model_dump()
    monkeypatch.setattr(mc, "call_server_tool_argv",
                        lambda cmd, name, args, timeout=0: json.dumps(payload))

    out = V.validate(_state(_recon()))
    assert out["critique"].fidelity_score == 0.3
    assert out["a2a"][-1]["payload"]["via"] == "mcp"


def test_validate_falls_back_when_mcp_unavailable(monkeypatch):
    monkeypatch.setenv("A2A_TRANSPORT", "mcp")

    def boom(*a, **k):
        raise RuntimeError("validator service down")

    monkeypatch.setattr(mc, "call_server_tool_argv", boom)
    fake = Critique(ok=True, fidelity_score=0.9, coverage_score=0.9, issues=[])
    monkeypatch.setattr(V.llm, "structured", lambda s, u, sch: fake)

    out = V.validate(_state(_recon()))
    assert out["critique"].fidelity_score == 0.9
    assert out["a2a"][-1]["payload"]["via"] == "inproc"  # degraded gracefully


# ----------------------------------------------------- real stdio service ---- #
def test_validator_service_real_stdio():
    import os

    env = {**os.environ, "VALIDATOR_DETERMINISTIC": "1"}

    async def go():
        async with mc.MCPClient(
            command=sys.executable,
            args=["-m", "openspec_archaeologist.mcp_validator_server"],
            env=env,
        ) as client:
            assert "validate_critique" in await client.list_tools()
            who = json.loads(await client.call("whoami", {}))
            crit = json.loads(await client.call(
                "validate_critique",
                {"specs": [s.model_dump() for s in _recon().specs], "contexts": ""},
            ))
            return who, crit

    who, crit = asyncio.run(go())
    assert who["role"] == "validator" and who["deterministic"] is True
    assert crit["fidelity_score"] == 0.5  # same deterministic judge, now over stdio
