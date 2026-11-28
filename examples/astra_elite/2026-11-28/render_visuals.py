#!/usr/bin/env python3
"""Render the astra_elite example visuals (PNG + SVG) from run.log / report.json.

Produces, in ./images/:
  * pipeline.png/.svg    — the LangGraph crew flow (the "graph"), nodes annotated
                           with their alignment-matrix criterion and this run's result
  * metrics.png/.svg     — efficiency per block: tokens and wall time (criterion 6)
  * runlog.png           — the live run.log as a terminal-style picture (the "log")
  * architecture.png/.svg— reconstructed domains (multimodal artefact)

Pure matplotlib (Agg) — no external converters. Deterministic.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

HERE = Path(__file__).resolve().parent
IMAGES = HERE / "images"
IMAGES.mkdir(exist_ok=True)

BG = "#0f1419"
FG = "#e6edf3"
ACCENT = "#58a6ff"
OK = "#3fb950"
LOOP = "#d29922"


def _parse_blocks(log_text: str) -> list[dict]:
    blocks: list[dict] = []
    rx = re.compile(
        r"\[(?P<t>\d\d:\d\d:\d\d)\] ■ END\s+(?P<name>\S+)\s+\((?P<ev>.*)\)"
        r"(?:\s+\+(?P<tok>\d+) tok)?(?:\s+(?P<sec>[\d.]+)s)?"
    )
    for line in log_text.splitlines():
        m = rx.search(line)
        if not m:
            continue
        blocks.append(
            {
                "t": m.group("t"),
                "name": m.group("name"),
                "tok": int(m.group("tok") or 0),
                "sec": float(m.group("sec") or 0.0),
            }
        )
    return blocks


def render_pipeline() -> None:
    nodes = [
        ("START", ""),
        ("explore", "crew.explorer.explore\nкрит.1 — узел/состояние"),
        ("analyze", "crew.analyst.analyze\nкрит.1,2 — structured + Router"),
        ("spec_author", "crew.spec_author.spec_author\nкрит.4,5 — A2A + tools/RAG"),
        ("validate", "crew.validator.validate\nкрит.2,6 — Reflector + качество"),
        ("curator", "crew.curator.curate\nкрит.3,6 — память + отчёт"),
        ("END", ""),
    ]
    fig, ax = plt.subplots(figsize=(16, 4.2), dpi=150)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.axis("off")

    n = len(nodes)
    w, h, gap = 1.55, 1.15, 0.55
    xs = [i * (w + gap) for i in range(n)]
    y = 0.6

    for i, (label, sub) in enumerate(nodes):
        x = xs[i]
        terminal = label in ("START", "END")
        fc = "#21262d"
        ec = OK if terminal else (ACCENT if i in (2, 4) else "#8b949e")
        box = FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.06,rounding_size=0.12",
            linewidth=2, edgecolor=ec, facecolor=fc,
        )
        ax.add_patch(box)
        ax.text(x + w / 2, y + h / 2 + (0.18 if sub else 0), label,
                ha="center", va="center", color=FG, fontsize=12, fontweight="bold")
        if sub:
            ax.text(x + w / 2, y + 0.34, sub, ha="center", va="center",
                    color="#8b949e", fontsize=7.2)
        if i:
            a = FancyArrowPatch((xs[i - 1] + w, y + h / 2), (x, y + h / 2),
                                arrowstyle="-|>", mutation_scale=16, color="#8b949e", lw=1.6)
            ax.add_patch(a)

    # Conditional edges (Router / Reflector) labels + loopback
    ax.text((xs[2] + xs[3]) / 2 + w / 2, y + h + 0.28, "Router: доменов>0 → spec_author",
            ha="center", color=ACCENT, fontsize=8)
    ax.text((xs[3] + xs[4]) / 2 + w / 2, y + h + 0.28, "Reflector: 'revise' | 'curate'",
            ha="center", color=LOOP, fontsize=8)
    loop = FancyArrowPatch((xs[4] + w / 2, y), (xs[3] + w / 2, y),
                           connectionstyle="arc3,rad=-0.45", arrowstyle="-|>",
                           mutation_scale=16, color=LOOP, lw=1.8, linestyle="--")
    ax.add_patch(loop)
    ax.text((xs[3] + xs[4]) / 2 + w / 2, y - 0.62,
            "цикл 2/2 (fidelity 0.92 → 0.89)", ha="center", color=LOOP, fontsize=8)

    ax.set_xlim(-0.3, xs[-1] + w + 0.3)
    ax.set_ylim(-0.9, y + h + 0.7)
    ax.set_title("openspec-archaeologist — граф крю (LangGraph): 5 агентов, Router + Reflector",
                 color=FG, fontsize=13, fontweight="bold", pad=14)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(IMAGES / f"pipeline.{ext}", facecolor=BG, bbox_inches="tight")
    plt.close(fig)


def render_metrics(blocks: list[dict]) -> None:
    # Merge repeated blocks (spec_author / validate run twice) by name, keep order.
    order: list[str] = []
    tok: dict[str, int] = {}
    sec: dict[str, float] = {}
    for b in blocks:
        if b["name"] in ("clone_repo",):
            continue
        order.append(b["name"])
        tok[b["name"]] = tok.get(b["name"], 0) + b["tok"]
        sec[b["name"]] = sec.get(b["name"], 0.0) + b["sec"]
    names = list(dict.fromkeys(order))
    labels = [f"{nm} ×{order.count(nm)}" if order.count(nm) > 1 else nm for nm in names]
    tvals = [tok[nm] for nm in names]
    svals = [sec[nm] for nm in names]

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.6), dpi=150)
    fig.patch.set_facecolor(BG)
    for ax, vals, title, color in (
        (a1, tvals, "Токены по блокам (эффективность)", ACCENT),
        (a2, svals, "Время по блокам, с", LOOP),
    ):
        ax.set_facecolor(BG)
        ypos = range(len(names))[::-1]
        ax.barh(list(ypos), vals, color=color, alpha=0.85)
        ax.set_yticks(list(ypos))
        ax.set_yticklabels(labels, color=FG, fontsize=8)
        ax.tick_params(axis="x", colors=FG, labelsize=8)
        for s in ax.spines.values():
            s.set_color("#30363d")
        ax.set_title(title, color=FG, fontsize=10)
        for yv, v in zip(ypos, vals):
            ax.text(v, yv, f"  {v:g}", va="center", color=FG, fontsize=7.5)
    tot_tok, tot_sec = sum(tvals), sum(svals)
    a2.set_xlabel(f"итого: {tot_tok} токенов, {tot_sec:.0f} c, $0.158", color=FG, fontsize=8)
    fig.suptitle("astra_elite — метрики прогона (критерий 6)", color=FG,
                 fontsize=12, fontweight="bold")
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(IMAGES / f"metrics.{ext}", facecolor=BG, bbox_inches="tight")
    plt.close(fig)


def render_runlog(log_text: str) -> None:
    lines = log_text.rstrip("\n").splitlines()
    h = max(4.0, 0.19 * len(lines))
    fig = plt.figure(figsize=(15, h), dpi=140)
    fig.patch.set_facecolor("#010409")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor("#010409")
    ax.axis("off")
    for i, ln in enumerate(lines):
        color = FG
        if "▶ START" in ln:
            color = ACCENT
        elif "■ END" in ln:
            color = OK
        elif ln.startswith("Итог") or ln.startswith("Итого"):
            color = "#f778ba"
        elif "] · " in ln:
            color = "#8b949e"
        ax.text(0.006, 1 - (i + 0.8) / (len(lines) + 1), ln, ha="left", va="top",
                color=color, fontsize=8.2, family="monospace", transform=ax.transAxes)
    ax.set_title("Живой лог прогона (out/run.log)", color=FG, fontsize=12,
                 loc="left", pad=8)
    fig.savefig(IMAGES / "runlog.png", facecolor="#010409", bbox_inches="tight")
    plt.close(fig)


def render_architecture(report: dict) -> None:
    doms = [d["name"] for d in (report.get("domains") or {}).get("domains", [])]
    if not doms:
        return
    fig, ax = plt.subplots(figsize=(11, 6), dpi=150)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.axis("off")
    cx, cy = 0.5, 0.5
    ax.text(cx, cy, "openspec/\n(восстановлено)", ha="center", va="center",
            color=FG, fontsize=11, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.5", fc="#21262d", ec=OK, lw=2))
    import math
    for i, d in enumerate(doms):
        ang = 2 * math.pi * i / len(doms) - math.pi / 2
        x, y = cx + 0.36 * math.cos(ang), cy + 0.38 * math.sin(ang)
        ax.text(x, y, d, ha="center", va="center", color=FG, fontsize=9,
                bbox=dict(boxstyle="round,pad=0.4", fc="#161b22", ec=ACCENT, lw=1.5))
        ax.annotate("", xy=(cx, cy), xytext=(x, y),
                    arrowprops=dict(arrowstyle="-|>", color="#8b949e", lw=1.2,
                                    shrinkA=16, shrinkB=30))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_title("astra_elite — восстановленные домены (мультимодальный артефакт)",
                 color=FG, fontsize=12, fontweight="bold")
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(IMAGES / f"architecture.{ext}", facecolor=BG, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    log_text = (HERE / "run.log").read_text(encoding="utf-8")
    report = json.loads((HERE / "report.json").read_text(encoding="utf-8"))
    blocks = _parse_blocks(log_text)
    render_pipeline()
    render_metrics(blocks)
    render_runlog(log_text)
    render_architecture(report)
    print("rendered:", sorted(p.name for p in IMAGES.glob("*")))


if __name__ == "__main__":
    main()
