"""Agent tools — filesystem scan, file reads, RAG search over code, doc search.

These are the tools an LLM step can call in one turn (course criterion 5:
≥2 tools). ``analyze_repo`` is adapted from the author's ``sdd-trainer``
(ADR-013, see NOTICE). ``search_code`` is a lightweight local vector index
(numpy cosine over ``text-embedding-3-small`` embeddings, ADR-010) — no heavy
vector DB dependency, which is enough for the reconstruction corpus.
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

import httpx
import numpy as np
from langchain_openai import OpenAIEmbeddings

from .config import Settings
from .models import RepoAnalysis
from . import trace

# --------------------------------------------------------------------------- #
# Repository scan (adapted from sdd-trainer, ADR-013)
# --------------------------------------------------------------------------- #
SOURCE_EXTS = {".py", ".js", ".ts", ".c", ".h", ".s", ".asm", ".go", ".rs", ".java", ".rb", ".sh"}
TEXT_EXTS = SOURCE_EXTS | {".md", ".txt", ".cfg", ".toml", ".yaml", ".yml", ".json", ".html"}
SKIP_DIRS = {".git", "node_modules", "venv", ".venv", "dist", "build", "__pycache__", ".pytest_cache"}


def iter_files(root: Path, max_files: int = 4000) -> list[Path]:
    """All non-ignored files under ``root`` (bounded)."""
    out: list[Path] = []
    for p in root.rglob("*"):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.is_file():
            out.append(p)
            if len(out) >= max_files:
                break
    return out


def analyze_repo(repo_path: str) -> RepoAnalysis:
    """Passive scan: OpenSpec presence + spec/changes evidence (no network, no LLM).

    ``has_openspec=False`` is valid evidence for a brownfield repo, not an error.
    A missing path raises ``FileNotFoundError``.
    """
    root = Path(repo_path)
    if not root.exists():
        raise FileNotFoundError(f"Репозиторий не найден: {repo_path!r}")

    openspec_dir = root / "openspec"
    if not openspec_dir.is_dir():
        return RepoAnalysis(
            repo_path=str(repo_path),
            has_openspec=False,
            summary="openspec/ не найден — это brownfield-репозиторий без спецификаций",
        )

    specs_dir = openspec_dir / "specs"
    spec_domains = (
        sorted(s.parent.name for s in specs_dir.glob("*/spec.md")) if specs_dir.is_dir() else []
    )
    changes_dir = openspec_dir / "changes"
    change_names = (
        sorted(
            e.name
            for e in changes_dir.iterdir()
            if e.is_dir() and e.name != "archive"
        )
        if changes_dir.is_dir()
        else []
    )
    shall = scenario = 0
    for spec_file in openspec_dir.rglob("spec.md"):
        text = spec_file.read_text(encoding="utf-8", errors="replace")
        shall += text.count("SHALL")
        scenario += text.count("#### Scenario:")
    summary = (
        f"openspec/ активен: спецификации — {', '.join(spec_domains) or '—'}; "
        f"SHALL — {shall}; сценариев — {scenario}"
    )
    return RepoAnalysis(
        repo_path=str(repo_path),
        has_openspec=True,
        spec_domains=spec_domains,
        change_names=change_names,
        shall_count=shall,
        scenario_count=scenario,
        summary=summary,
    )


def read_file(repo_path: str, rel_path: str, max_chars: int = 20000) -> str:
    """Read one text file inside the repo (bounded, traversal-safe)."""
    root = Path(repo_path).resolve()
    target = (root / rel_path).resolve()
    if root not in target.parents and target != root:
        raise ValueError(f"Путь вне репозитория: {rel_path!r}")
    if target.suffix.lower() not in TEXT_EXTS:
        return f"[binary/non-text file skipped: {rel_path}]"
    return target.read_text(encoding="utf-8", errors="replace")[:max_chars]


def list_tree(repo_path: str, max_files: int = 4000) -> list[str]:
    """Relative paths of all files under the repo (bounded)."""
    root = Path(repo_path)
    return sorted(str(p.relative_to(root)) for p in iter_files(root, max_files))


def clone_repo(url: str, dest: str | None = None) -> str:
    """Shallow-clone a repository locally (ADR-011)."""
    dest = dest or tempfile.mkdtemp(prefix="archaeo-")
    subprocess.run(["git", "clone", "--depth", "1", url, dest], check=True, capture_output=True)
    return dest


# --------------------------------------------------------------------------- #
# RAG over code (ADR-010)
# --------------------------------------------------------------------------- #
class CodeIndex:
    """Tiny local vector index: chunk → embed → cosine search."""

    def __init__(self, repo_path: str, chunk_lines: int = 60) -> None:
        self.repo_path = repo_path
        self.chunks: list[tuple[str, str]] = []  # (rel_path, text)
        root = Path(repo_path)
        for p in iter_files(root):
            if p.suffix.lower() not in SOURCE_EXTS:
                continue
            try:
                lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
            except OSError:
                continue
            rel = str(p.relative_to(root))
            for i in range(0, len(lines), chunk_lines):
                block = "\n".join(lines[i : i + chunk_lines]).strip()
                if block:
                    self.chunks.append((rel, block))
        self._vectors: np.ndarray | None = None
        self._embeddings: OpenAIEmbeddings | None = None

    def _embed(self, texts: list[str]) -> np.ndarray:
        if self._embeddings is None:
            s = Settings.from_env()
            self._embeddings = OpenAIEmbeddings(
                model=s.embedding_model, api_key=s.api_key, base_url=s.base_url
            )
        vecs = np.array(self._embeddings.embed_documents(texts), dtype=float)
        norms = np.linalg.norm(vecs, axis=1, keepdims=True)
        return vecs / np.clip(norms, 1e-9, None)

    def build(self) -> "CodeIndex":
        if self.chunks:
            self._vectors = self._embed([c[1] for c in self.chunks])
        return self

    def search(self, query: str, k: int = 5) -> list[dict]:
        """Top-k chunks by cosine similarity."""
        if self._vectors is None:
            self.build()
        if self._vectors is None or not self.chunks:
            return []
        q = self._embed([query])[0]
        sims = self._vectors @ q
        order = np.argsort(-sims)[:k]
        hits = [
            {"path": self.chunks[i][0], "score": float(sims[i]), "text": self.chunks[i][1]}
            for i in order
        ]
        trace.emit(trace.rag(query, [(h["path"], h["score"]) for h in hits]))
        return hits


def search_docs(query: str, max_results: int = 5) -> list[dict]:
    """Fresh OpenSpec/SDD docs via Tavily (optional; needs TAVILY_API_KEY)."""
    s = Settings.from_env()
    if not s.tavily_api_key:
        return []
    resp = httpx.post(
        "https://api.tavily.com/search",
        json={"api_key": s.tavily_api_key, "query": query, "max_results": max_results},
        timeout=30,
    )
    resp.raise_for_status()
    return [
        {"title": r.get("title", ""), "url": r.get("url", ""), "content": r.get("content", "")}
        for r in resp.json().get("results", [])
    ]


def detect_languages(repo_path: str) -> dict[str, int]:
    """Count files per extension."""
    counts: dict[str, int] = {}
    for p in iter_files(Path(repo_path)):
        counts[p.suffix.lower() or "(none)"] = counts.get(p.suffix.lower() or "(none)", 0) + 1
    return dict(sorted(counts.items(), key=lambda kv: -kv[1]))
