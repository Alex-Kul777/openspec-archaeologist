"""Tests for memory management (course Занятие 3 alignment)."""
import tempfile

from openspec_archaeologist import memory as M


def test_trim_log_keeps_tail():
    # Trimming is still bounded (keeps the most recent KEEP_LAST lines)…
    log = [f"line-{i}" for i in range(M.KEEP_LAST + 200)]
    kept = M.trim_log(log)
    assert len(kept) == M.KEEP_LAST
    assert kept[-1] == log[-1]
    # …and an explicit budget still trims to exactly the requested tail.
    small = M.trim_log([f"line-{i}" for i in range(30)], keep_last=8)
    assert small == [f"line-{i}" for i in range(22, 30)]


def test_rolling_summary_respects_budget():
    s = ""
    for i in range(30):
        s = M.rolling_summary(s, "очень длинное наблюдение о репозитории " * 10)
    assert M.approx_tokens(s) <= M.SCRATCH_BUDGET
    assert s  # never empty while at least one note exists


def test_long_term_store_roundtrip():
    with tempfile.TemporaryDirectory() as td:
        M.save_observation("astra_elite", "6 доменов, fidelity 0.83", memory_dir=td)
        M.save_observation("astra_elite", "второй прогон ок", memory_dir=td)
        text = M.load_observations("astra_elite", memory_dir=td)
        assert "fidelity 0.83" in text and "второй прогон" in text


def test_long_term_store_refuses_secrets():
    with tempfile.TemporaryDirectory() as td:
        try:
            M.save_observation("x", "api_key=sk-secret", memory_dir=td)
        except ValueError:
            return
        raise AssertionError("secret-looking note must be refused")


def test_trim_by_tokens():
    text = "a" * 1000
    short = M.trim_by_tokens(text, budget=10)
    assert len(short) <= 10 * 4 + 1
