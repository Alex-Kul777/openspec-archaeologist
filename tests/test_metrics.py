"""Tests for efficiency/quality metrics (course 7, ADR-012)."""
from openspec_archaeologist.metrics import (
    METER,
    TokenMeter,
    count_tokens,
    error_rate,
    price_for,
    reward_simulation,
    success_rate,
    win_rate,
)


def test_count_tokens_tiktoken():
    n = count_tokens("hello world, this is a tokenizer test")
    assert n >= 6  # ~8 tokens with cl100k/o200k


def test_price_lookup():
    assert price_for("gpt-5.1") == (1.25, 10.00)
    assert price_for("gpt-5-mini")[0] == 0.25
    pin, pout = price_for("totally-unknown-model")
    assert pin > 0 and pout > 0


def test_token_meter_cost_and_snapshot():
    m = TokenMeter()
    m.add("gpt-5-mini", prompt_tokens=1_000_000, completion_tokens=1_000_000)
    assert abs(m.cost_usd() - (0.25 + 2.00)) < 1e-6
    snap = m.snapshot()
    assert snap["totals"]["calls"] == 1
    assert snap["models"]["gpt-5-mini"]["total_tokens"] == 2_000_000


def test_token_meter_record_usage_metadata():
    class FakeDetails(dict):
        pass

    class FakeReply:
        usage_metadata = {
            "input_tokens": 10,
            "output_tokens": 5,
            "output_tokens_details": {"reasoning_tokens": 3},
        }

    m = TokenMeter()
    m.record(FakeReply(), "gpt-5.1")
    u = m.snapshot()["models"]["gpt-5.1"]
    # reasoning_tokens is a subset of completion_tokens -> total = prompt+completion
    assert u == {"calls": 1, "prompt_tokens": 10, "completion_tokens": 5,
                 "reasoning_tokens": 3, "total_tokens": 15}


def test_rates():
    rs = [True, True, False, True]
    assert success_rate(rs) == 0.75
    assert error_rate(rs) == 0.25
    assert success_rate([]) == 0.0


def test_reward_simulation_bounds():
    r_same = reward_simulation("the tokenizer splits text", "the tokenizer splits text")
    r_diff = reward_simulation("alpha beta", "gamma delta")
    assert r_same == 1.0
    assert r_diff == 0.0


def test_win_rate():
    assert win_rate(["A", "B", "A", "TIE"]) == 0.5
    assert win_rate(["a", "A", "a"], winner="A") == 1.0


def test_module_meter_exists():
    assert isinstance(METER, TokenMeter)
