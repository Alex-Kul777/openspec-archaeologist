"""Efficiency and quality metrics (course module 7, ADR-012).

Two halves, mirroring the course notebook:

Efficiency — token accounting and USD cost. ```count_tokens``` uses tiktoken
when the tokenizer is available and falls back to a ~4 chars/token estimate
(the same heuristic as ```memory.approx_tokens```). ```TokenMeter``` accumulates
usage reported by the LLM gateway (```usage_metadata``` on LangChain replies)
per model, including reasoning tokens, and prices the run per 1M tokens.

Quality — success/error rate over a series of runs, reward (simulated overlap
score and LLM-as-a-judge), side-by-side (SbS) comparisons and win rate over a
series of judged pairs. Elo is *not* implemented: it needs many matches between
several systems; the product compares one system against ground truth instead
(see ```eval/``` precision/recall/F1 harness).
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from typing import Iterable, Sequence

from pydantic import BaseModel, Field

#: Price per 1M tokens (USD): (input, output). Editable via env, see price_for.
PRICES: dict[str, tuple[float, float]] = {
    "gpt-5.1": (1.25, 10.00),
    "gpt-5-mini": (0.25, 2.00),
    "GigaChat/GigaChat-3-Pro": (0.60, 1.80),
}

_FALLBACK_PRICE = (1.00, 4.00)  # unknown models: mid-range estimate


class BudgetExceeded(RuntimeError):
    """Raised when a run's accumulated LLM cost passes the configured budget.

    A hard stop so a runaway loop cannot silently burn the gateway key's whole
    budget (a single unbounded call once cost $3.07 — see docs/adr/ADR.md).
    """


def price_for(model: str) -> tuple[float, float]:
    """(input, output) USD per 1M tokens; env overrides win."""
    env_in = os.environ.get("PRICE_IN_PER_1M")
    env_out = os.environ.get("PRICE_OUT_PER_1M")
    if env_in and env_out:
        return float(env_in), float(env_out)
    for key, price in PRICES.items():
        if model.endswith(key) or key in model:
            return price
    return _FALLBACK_PRICE


def cost_for(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    """USD cost of a single call (input+output), for per-call log lines."""
    pin, pout = price_for(model)
    return round(prompt_tokens * pin / 1e6 + completion_tokens * pout / 1e6, 6)


def count_tokens(text: str, model: str = "gpt-5-mini") -> int:
    """Token count via tiktoken; falls back to ~4 chars/token offline."""
    try:
        import tiktoken

        enc = tiktoken.encoding_for_model(model)
    except Exception:
        try:
            import tiktoken

            enc = tiktoken.get_encoding("cl100k_base")
        except Exception:
            return max(1, len(text) // 4)
    return len(enc.encode(text))


@dataclass
class _ModelUsage:
    calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    reasoning_tokens: int = 0

    @property
    def total_tokens(self) -> int:
        # ``reasoning_tokens`` is a *breakdown* of ``completion_tokens`` (OpenAI/
        # LangChain report it as ``output_tokens_details.reasoning_tokens``, a
        # subset of ``output_tokens``) — do not add it again here (no double count).
        return self.prompt_tokens + self.completion_tokens


class TokenMeter:
    """Accumulates LLM usage per model and prices the run (course 7: efficiency)."""

    def __init__(self, budget_usd: float | None = None) -> None:
        self._by_model: dict[str, _ModelUsage] = {}
        if budget_usd is None:
            env = os.environ.get("LLM_BUDGET_USD")
            budget_usd = float(env) if env else None
        self.budget_usd = budget_usd

    def add(self, model: str, prompt_tokens: int, completion_tokens: int,
            reasoning_tokens: int = 0) -> None:
        u = self._by_model.setdefault(model, _ModelUsage())
        u.calls += 1
        u.prompt_tokens += prompt_tokens
        u.completion_tokens += completion_tokens
        u.reasoning_tokens += reasoning_tokens
        self._check_budget()

    def _check_budget(self) -> None:
        """Abort the run if accumulated cost passed ``budget_usd`` (if set)."""
        if self.budget_usd is not None and self.cost_usd() > self.budget_usd:
            raise BudgetExceeded(
                f"LLM cost {self.cost_usd():.4f}$ exceeded budget {self.budget_usd:.4f}$ — "
                "aborting run (raise LLM_BUDGET_USD or reduce calls)."
            )

    def record(self, reply, model: str) -> None:
        """Feed a LangChain AIMessage: reads usage_metadata if present."""
        um = getattr(reply, "usage_metadata", None) or {}
        if um.get("input_tokens") or um.get("output_tokens"):
            self.add(
                model,
                um.get("input_tokens", 0),
                um.get("output_tokens", 0),
                (um.get("output_tokens_details") or {}).get("reasoning_tokens", 0),
            )

    def cost_usd(self) -> float:
        total = 0.0
        for model, u in self._by_model.items():
            pin, pout = price_for(model)
            # reasoning is already inside completion_tokens → charge it once.
            total += u.prompt_tokens * pin / 1e6 + u.completion_tokens * pout / 1e6
        return round(total, 6)

    def snapshot(self) -> dict:
        """Flat JSON-friendly dict for reports (eval/ writes these)."""
        models = {
            m: {"calls": u.calls, "prompt_tokens": u.prompt_tokens,
                "completion_tokens": u.completion_tokens,
                "reasoning_tokens": u.reasoning_tokens,
                "total_tokens": u.total_tokens}
            for m, u in self._by_model.items()
        }
        totals = {
            "calls": sum(u.calls for u in self._by_model.values()),
            "total_tokens": sum(u.total_tokens for u in self._by_model.values()),
        }
        return {"models": models, "totals": totals, "cost_usd": self.cost_usd()}


#: Module-level meter used by llm.ask/llm.structured (efficiency accounting).
METER = TokenMeter()


# ---------------------------------------------------------------- quality ----

def success_rate(results: Sequence[bool]) -> float:
    """Share of successful runs (course 7: Success Rate)."""
    return round(sum(1 for r in results if r) / len(results), 4) if results else 0.0


def error_rate(results: Sequence[bool]) -> float:
    """Share of failed runs (course 7: Error Rate, ER)."""
    return round(1.0 - success_rate(results), 4) if results else 0.0


def _norm_tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-zа-яё0-9]+", text.lower()) if len(t) > 2}


def reward_simulation(answer: str, reference: str) -> float:
    """Automatic reward: Jaccard overlap of content tokens, 0..1 (no LLM)."""
    a, b = _norm_tokens(answer), _norm_tokens(reference)
    return round(len(a & b) / len(a | b), 4) if a | b else 0.0


class JudgeVerdict(BaseModel):
    """LLM-as-a-judge output: a bounded score plus a short rationale."""

    score: float = Field(ge=0.0, le=1.0, description="0.0 = полноcтью неверно, 1.0 = идеально")
    rationale: str = ""


class SbSVerdict(BaseModel):
    """Side-by-side verdict: which answer wins, or a tie."""

    winner: str = Field(pattern="^(A|B|TIE)$")
    rationale: str = ""


def llm_judge_reward(question: str, answer: str, reference: str) -> JudgeVerdict:
    """Reward via LLM-as-a-judge (structured output; course 7)."""
    from . import llm

    return llm.structured(
        system="Ты — строгий оценщик ответов. Сравни ответ с эталоном и верни score 0..1 и краткое обоснование.",
        user=f"Вопрос: {question}\n\nОтвет:\n{answer}\n\nЭталон:\n{reference}",
        schema=JudgeVerdict,
        model="fast",
    )


def sbs_judge(question: str, answer_a: str, answer_b: str) -> SbSVerdict:
    """Side-by-side comparison via LLM-as-a-judge: A, B or TIE."""
    from . import llm

    return llm.structured(
        system="Ты — судья парного сравнения (side-by-side). Верни winner: A, B или TIE и краткое обоснование.",
        user=f"Вопрос: {question}\n\nОтвет A:\n{answer_a}\n\nОтвет B:\n{answer_b}",
        schema=SbSVerdict,
        model="fast",
    )


def win_rate(judgments: Iterable[str], winner: str = "A") -> float:
    """Share of judged pairs won by `winner` ('A'|'B'|'TIE' counted separately)."""
    js = [j.strip().upper() for j in judgments]
    return round(sum(1 for j in js if j == winner.upper()) / len(js), 4) if js else 0.0
