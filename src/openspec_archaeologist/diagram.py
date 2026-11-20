"""Multimodal artefact — architecture diagram of reconstructed specs (ADR-012).

Course module «Мультимодальность»: a MAS must produce at least one multimodal
artefact. Here that artefact is a deterministic SVG diagram: domains become
boxes, relations (domains sharing evidence files) become edges. No external
renderer or network call is needed — the SVG is written with plain string
formatting, so the artefact is reproducible offline.

Also emits a Mermaid ``graph LR`` text for embedding into markdown reports.
"""
from __future__ import annotations

import html
from pathlib import Path

from .models import DomainMap

# --- layout constants (px) -------------------------------------------------
BOX_W, BOX_H, GAP_X, GAP_Y = 220, 64, 60, 36
PAD = 24


def domain_relations(dm: DomainMap) -> list[tuple[str, str]]:
    """Edges = pairs of domains that share at least one evidence path (symbol)."""
    ev: dict[str, set[str]] = {}
    for d in dm.domains:
        ev[d.name] = {e.strip() for e in d.evidence if e.strip()}
    names = [d.name for d in dm.domains]
    edges: list[tuple[str, str]] = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if ev[a] & ev[b]:
                edges.append((a, b))
    return edges


def mermaid(dm: DomainMap) -> str:
    """Mermaid ``graph LR`` source for the domain map."""
    lines = ["graph LR"]
    for d in dm.domains:
        lines.append(f'    {d.name}["{d.name}"]')
    for a, b in domain_relations(dm):
        lines.append(f"    {a} --> {b}")
    return "\n".join(lines)


def render_domain_svg(dm: DomainMap, out_path: str | Path) -> Path:
    """Write an SVG diagram of domains/relations; returns the written path."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    names = [d.name for d in dm.domains]
    cols = max(1, min(3, len(names))) if names else 1
    rows = (len(names) + cols - 1) // cols if names else 1
    width = PAD * 2 + cols * BOX_W + (cols - 1) * GAP_X
    height = PAD * 2 + rows * BOX_H + (rows - 1) * GAP_Y + 30

    pos: dict[str, tuple[int, int]] = {}
    for i, name in enumerate(names):
        r, c = divmod(i, cols)
        pos[name] = (PAD + c * (BOX_W + GAP_X), PAD + 30 + r * (BOX_H + GAP_Y))

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="sans-serif">',
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        f'<text x="{PAD}" y="{PAD}" font-size="16" font-weight="bold">'
        f'Architecture: {len(names)} domain(s)</text>',
    ]
    for name, (x, y) in pos.items():
        parts.append(f'<rect x="{x}" y="{y}" width="{BOX_W}" height="{BOX_H}" rx="8" '
                     f'fill="#eef3ff" stroke="#3b5bdb" stroke-width="2"/>')
        parts.append(f'<text x="{x + 12}" y="{y + BOX_H // 2 + 5}" font-size="13" '
                     f'fill="#1b2559">{html.escape(name)}</text>')
    for a, b in domain_relations(dm):
        ax, ay = pos[a]
        bx, by = pos[b]
        parts.append(f'<line x1="{ax + BOX_W}" y1="{ay + BOX_H // 2}" '
                     f'x2="{bx}" y2="{by + BOX_H // 2}" stroke="#8da2d6" stroke-width="2"/>')
    parts.append("</svg>")
    out.write_text("\n".join(parts), encoding="utf-8")
    return out
