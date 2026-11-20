"""Evaluation harness — measures reconstruction quality against ground truth.

Ground truth = a repository that already has ``openspec/specs/*``; we hide it
and reconstruct from code, then compare. Metrics (ADR-012):

- **recall** — share of ground-truth requirements matched by generated ones.
- **precision** — share of generated requirements that match a ground-truth one.
- **fidelity** — Validator's score, if present in the report.
- **structural** — requirements containing SHALL + scenarios WHEN/THEN.

Matching is embedding-based (cosine, greedy 1-1) — deterministic, no LLM.
"""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from langchain_openai import OpenAIEmbeddings

from ..config import Settings

REQ_RE = re.compile(r"^###\s+Requirement:\s*(.+)$", re.MULTILINE)
SHALL_RE = re.compile(r"SHALL")


@dataclass
class RequirementText:
    domain: str
    text: str


def load_ground_truth(repo_path: str) -> list[RequirementText]:
    """Parse ground-truth specs into (domain, requirement) pairs.

    Includes both stable specs (``openspec/specs/*/spec.md``) and change deltas
    (``openspec/changes/**/specs/*/spec.md``, incl. ``archive/``) — the full set
    of specifications the project ever declared.
    """
    root = Path(repo_path) / "openspec"
    specs: list[Path] = list((root / "specs").glob("*/spec.md"))
    specs += list((root / "changes").rglob("spec.md"))
    out: list[RequirementText] = []
    for spec in sorted(set(specs)):
        text = spec.read_text(encoding="utf-8", errors="replace")
        domain = spec.parent.name
        blocks = re.split(r"\n(?=### Requirement:)", text)
        for b in blocks:
            m = REQ_RE.search(b)
            if m:
                # keep only the requirement statement (drop scenario blocks)
                head = re.split(r"\n#### Scenario:", b)[0].strip()
                out.append(RequirementText(domain=domain, text=head))
    return out


def load_generated(report_path: str) -> list[RequirementText]:
    """Parse a CLI report.json into (domain, requirement) pairs."""
    data = json.loads(Path(report_path).read_text(encoding="utf-8"))
    recon = data.get("reconstruction") or {}
    out: list[RequirementText] = []
    for spec in recon.get("specs", []):
        for r in spec.get("requirements", []):
            out.append(
                RequirementText(
                    domain=spec.get("domain", "?"),
                    text=f"{r.get('name','')}: {r.get('text','')}",
                )
            )
    return out


def _embed(texts: list[str]) -> np.ndarray:
    s = Settings.from_env()
    emb = OpenAIEmbeddings(model=s.embedding_model, api_key=s.api_key, base_url=s.base_url)
    v = np.array(emb.embed_documents(texts), dtype=float)
    return v / np.clip(np.linalg.norm(v, axis=1, keepdims=True), 1e-9, None)


def match(gt: list[RequirementText], gen: list[RequirementText], threshold: float = 0.6) -> dict:
    """Greedy 1-1 embedding match; returns precision/recall/F1 + pairs."""
    if not gt or not gen:
        return {
            "precision": 0.0, "recall": 0.0, "f1": 0.0,
            "matched": 0, "gt_total": len(gt), "gen_total": len(gen), "pairs": [],
        }
    g = _embed([r.text for r in gt])
    q = _embed([r.text for r in gen])
    sims = q @ g.T  # gen x gt
    pairs: list[tuple[int, int, float]] = []
    used_gt: set[int] = set()
    for gi in np.argsort(-sims.max(axis=1)):
        gj = int(np.argmax(sims[gi]))
        if gj in used_gt or sims[gi, gj] < threshold:
            continue
        used_gt.add(gj)
        pairs.append((int(gi), gj, float(sims[gi, gj])))
    matched = len(pairs)
    precision = matched / len(gen)
    recall = matched / len(gt)
    f1 = 0.0 if precision + recall == 0 else 2 * precision * recall / (precision + recall)
    return {
        "precision": round(precision, 3),
        "recall": round(recall, 3),
        "f1": round(f1, 3),
        "matched": matched,
        "gt_total": len(gt),
        "gen_total": len(gen),
        "pairs": pairs,
    }


def structural(gen: list[RequirementText]) -> dict:
    """Structural validity of generated requirements."""
    with_shall = sum(1 for r in gen if SHALL_RE.search(r.text))
    return {
        "requirements": len(gen),
        "with_shall": with_shall,
        "shall_ratio": round(with_shall / len(gen), 3) if gen else 0.0,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Score a reconstruction against ground truth")
    ap.add_argument("--ground-truth", required=True, help="repo that has openspec/specs (e.g. sdd-trainer)")
    ap.add_argument("--report", required=True, help="report.json produced by the CLI")
    ap.add_argument("--threshold", type=float, default=0.5)
    args = ap.parse_args(argv)

    gt = load_ground_truth(args.ground_truth)
    gen = load_generated(args.report)
    source = json.loads(Path(args.report).read_text(encoding="utf-8"))
    result = {
        "match": match(gt, gen, args.threshold),
        "structural": structural(gen),
        # Efficiency (tokens/USD) pulled straight from the CLI report (ADR-012).
        "usage": source.get("usage"),
        "diagram": source.get("diagram", ""),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
