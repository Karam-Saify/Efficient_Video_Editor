"""S-25: src/cost/metrics — cost per prompt with a hard cap (ADR-0011), escalation rate (ADR-0008/0017),
cache hit rate from usage.jsonl cache_read tokens (ADR-0019 fields), recipe coverage, and the CLI."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from src.common import ROOT
from src.cost import metrics as M
from src.recipes import RECIPES_DIR

# Fixture usage.jsonl in the exact usage/1 shape written by src.cost.usage.log_llm_call (sort_keys, all 4 token
# classes). Story: a score call (haiku, cache write), a cache-hit retry of it, a plan decision on haiku that
# escalates to sonnet, and a second plan decision that does not escalate.
FIXTURE_USAGE = "\n".join(json.dumps(r, sort_keys=True) for r in [
    {"schema": "usage/1", "stage": "score", "model": "claude-haiku-5-5", "attempt": 1, "ok": False,
     "latency_s": 0.8, "input_tokens": 200, "cache_read_input_tokens": 0, "cache_creation_input_tokens": 2000,
     "output_tokens": 100, "error": "E_SCHEMA: missing pick"},
    {"schema": "usage/1", "stage": "score", "model": "claude-haiku-5-5", "attempt": 2, "ok": True,
     "latency_s": 0.5, "input_tokens": 220, "cache_read_input_tokens": 2000, "cache_creation_input_tokens": 0,
     "output_tokens": 100},
    {"schema": "usage/1", "stage": "plan", "model": "claude-haiku-5-5", "attempt": 1, "ok": False,
     "latency_s": 0.6, "input_tokens": 300, "cache_read_input_tokens": 2000, "cache_creation_input_tokens": 0,
     "output_tokens": 150, "error": "E_RECIPE_MISS"},
    {"schema": "usage/1", "stage": "plan", "model": "claude-sonnet-5-5", "attempt": 1, "ok": True,
     "latency_s": 2.1, "input_tokens": 300, "cache_read_input_tokens": 0, "cache_creation_input_tokens": 1000,
     "output_tokens": 400},
    {"schema": "usage/1", "stage": "plan", "model": "claude-haiku-5-5", "attempt": 1, "ok": True,
     "latency_s": 0.4, "input_tokens": 280, "cache_read_input_tokens": 2000, "cache_creation_input_tokens": 0,
     "output_tokens": 120},
]) + "\n"


@pytest.fixture
def usage_file(tmp_path: Path) -> Path:
    p = tmp_path / "cache" / "vid" / "usage.jsonl"
    p.parent.mkdir(parents=True)
    p.write_text(FIXTURE_USAGE, encoding="utf-8")
    return p


def _rows(p: Path) -> list[dict]:
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines()]


# ---- cost per prompt + hard cap (ADR-0011) ----

def test_prompt_cost_uses_the_rows_model_price_and_all_token_classes() -> None:
    row = {"model": "claude-sonnet-5-5", "input_tokens": 1_000_000, "cache_read_input_tokens": 1_000_000,
           "cache_creation_input_tokens": 1_000_000, "output_tokens": 1_000_000}
    # 2.00 uncached + 0.10 cache read + 2.50 cache write + 10.00 output (explicit Sonnet 5.5 cache prices)
    assert M.prompt_cost(row, cap_usd=None) == pytest.approx(14.60)


def test_prompt_cost_at_the_cap_passes_and_above_it_raises_a_coded_error() -> None:
    row = {"model": "claude-haiku-5-5", "input_tokens": 0, "cache_read_input_tokens": 0,
           "cache_creation_input_tokens": 0, "output_tokens": 20_000}  # 20k * 0.50 / 1e6 = $0.01 exactly
    assert M.prompt_cost(row, cap_usd=0.01) == pytest.approx(0.01)
    row["output_tokens"] = 20_001
    with pytest.raises(M.CostCapExceeded) as e:
        M.prompt_cost(row, cap_usd=0.01)
    assert e.value.code == "E_COST_CAP"
    assert str(e.value).startswith("E_COST_CAP: ")
    assert e.value.cost_usd > e.value.cap_usd == 0.01


def test_default_cap_is_the_adr_0011_ceiling() -> None:
    assert M.DEFAULT_PROMPT_CAP_USD == 0.01


def test_cost_cap_error_is_a_value_error_with_the_offending_row_context() -> None:
    row = {"stage": "plan", "model": "claude-opus-5-5", "attempt": 2, "output_tokens": 1_000_000}
    with pytest.raises(ValueError, match=r"E_COST_CAP: .*stage=plan.*claude-opus-5-5.*attempt=2"):
        M.prompt_cost(row)


def test_unknown_model_price_is_a_coded_error_not_a_silent_zero() -> None:
    with pytest.raises(M.MetricsError) as e:
        M.prompt_cost({"model": "fake-llm", "input_tokens": 1})
    assert e.value.code == "E_PRICE_UNKNOWN"


def test_custom_prices_override_the_defaults() -> None:
    prices = {"fake-llm": {"input_usd_per_mtok": 1.0, "output_usd_per_mtok": 1.0}}
    assert M.prompt_cost({"model": "fake-llm", "input_tokens": 1000}, prices=prices) == pytest.approx(0.001)


def test_negative_cap_is_refused() -> None:
    with pytest.raises(M.MetricsError) as e:
        M.prompt_cost({"model": "claude-haiku-5-5"}, cap_usd=-1)
    assert e.value.code == "E_COST_CAP_INVALID"


def test_prompt_cost_stats_over_the_fixture(usage_file: Path) -> None:
    s = M.prompt_cost_stats(_rows(usage_file))
    costs = [M.prompt_cost(r, cap_usd=None) for r in _rows(usage_file)]
    assert s["calls"] == 5
    assert s["total_usd"] == pytest.approx(sum(costs))
    assert s["max_usd"] == pytest.approx(max(costs))
    assert s["mean_usd"] == pytest.approx(sum(costs) / 5)
    assert s["cap_usd"] == 0.01 and s["over_cap"] == 0
    # the sonnet escalation is the most expensive prompt: 300*2 + 1000*2.5 + 400*10 per 1e6
    assert s["max_usd"] == pytest.approx((600 + 2500 + 4000) / 1e6)


def test_prompt_cost_stats_raises_on_the_first_row_over_the_cap(usage_file: Path) -> None:
    with pytest.raises(M.CostCapExceeded):
        M.prompt_cost_stats(_rows(usage_file), cap_usd=0.005)


def test_prompt_cost_stats_of_no_rows_is_zero_calls_not_a_crash() -> None:
    s = M.prompt_cost_stats([])
    assert s["calls"] == 0 and s["total_usd"] == 0.0 and s["max_usd"] is None and s["mean_usd"] is None


# ---- escalation rate (ADR-0008 / ADR-0017: small model first, large model only on a miss) ----

def test_escalation_rate_counts_large_first_attempts_per_small_decision(usage_file: Path) -> None:
    e = M.escalation_rate(_rows(usage_file))
    # small-tier decisions: score#1, plan#1 (miss), plan#1 (hit) = 3; escalations: the one sonnet plan call
    assert e["decisions"] == 3 and e["escalations"] == 1
    assert e["rate"] == pytest.approx(1 / 3)
    assert e["by_stage"]["plan"] == {"decisions": 2, "escalations": 1, "rate": 0.5}
    assert e["by_stage"]["score"] == {"decisions": 1, "escalations": 0, "rate": 0.0}


def test_retries_are_not_new_decisions_or_escalations() -> None:
    rows = [{"stage": "s", "model": "claude-haiku-5-5", "attempt": a, "ok": a == 3} for a in (1, 2, 3)]
    rows += [{"stage": "s", "model": "claude-sonnet-5-5", "attempt": a, "ok": a == 2} for a in (1, 2)]
    e = M.escalation_rate(rows)
    assert (e["decisions"], e["escalations"]) == (1, 1)


def test_escalation_rate_with_no_small_tier_calls_is_null_and_flagged() -> None:
    e = M.escalation_rate([{"stage": "plan", "model": "claude-sonnet-5-5", "attempt": 1, "ok": True}])
    assert e["rate"] is None and e["large_without_small"] == 1


def test_unknown_models_are_counted_apart_not_guessed() -> None:
    e = M.escalation_rate([{"stage": "plan", "model": "fake-llm", "attempt": 1, "ok": True}])
    assert e["unknown_model_calls"] == 1 and e["decisions"] == 0 and e["rate"] is None


def test_model_tiers() -> None:
    assert M.model_tier("claude-haiku-5-5") == "small"
    assert M.model_tier("claude-sonnet-5-5") == "large"
    assert M.model_tier("claude-opus-5-5") == "large"
    assert M.model_tier("fake-llm") is None


# ---- cache hit rate (ADR-0019 fields) ----

def test_cache_hit_rate_from_cache_read_tokens(usage_file: Path) -> None:
    c = M.cache_hit_rate(_rows(usage_file))
    assert c["calls"] == 5 and c["hit_calls"] == 3
    assert c["hit_rate"] == pytest.approx(3 / 5)
    read = 2000 * 3
    total_in = (200 + 220 + 300 + 300 + 280) + read + (2000 + 1000)
    assert c["cache_read_input_tokens"] == read
    assert c["cache_read_token_share"] == pytest.approx(read / total_in)


def test_cache_hit_rate_matches_summarize_usage_token_share(usage_file: Path) -> None:
    from src.cost import summarize_usage
    rows = _rows(usage_file)
    assert M.cache_hit_rate(rows)["cache_read_token_share"] == pytest.approx(
        summarize_usage(rows)["cached_input_share"])


def test_cache_hit_rate_treats_a_missing_class_as_zero_and_empty_as_null() -> None:
    c = M.cache_hit_rate([{"model": "m", "input_tokens": 10}])
    assert c["hit_calls"] == 0 and c["hit_rate"] == 0.0
    e = M.cache_hit_rate([])
    assert e["hit_rate"] is None and e["cache_read_token_share"] is None


def test_malformed_token_count_is_refused() -> None:
    with pytest.raises(ValueError):
        M.cache_hit_rate([{"cache_read_input_tokens": -5}])


# ---- recipe coverage ----

def _write_recipe(d: Path, name: str, recipe: dict) -> None:
    (d / name).write_text(json.dumps(recipe, ensure_ascii=False), encoding="utf-8")


def test_recipe_coverage_counts_recipes_with_nothing_unrendered(tmp_path: Path) -> None:
    base = json.loads((RECIPES_DIR / "R08-faq-answer.json").read_text(encoding="utf-8"))
    covered = {k: v for k, v in base.items() if k != "needs"} | {"id": "T1"}
    _write_recipe(tmp_path, "a.json", covered)
    _write_recipe(tmp_path, "b.json", base | {"id": "T2"})  # still needs keyword_highlight
    _write_recipe(tmp_path, "c.json", {"id": "BROKEN"})  # fails the recipe schema
    r = M.recipe_coverage(tmp_path)
    assert (r["total"], r["covered"], r["invalid"]) == (3, 1, 1)
    assert r["coverage"] == pytest.approx(1 / 3)
    assert r["covered_ids"] == ["T1"]
    assert r["uncovered"]["T2"] == ["needs[]=keyword_highlight"]
    assert "c.json" in r["invalid_files"]


def test_recipe_coverage_of_the_repo_matches_the_compiler() -> None:
    from src.recipes import load_recipe, unrendered
    files = sorted(RECIPES_DIR.glob("*.json"))
    want = sum(1 for f in files if not unrendered(load_recipe(f)))
    r = M.recipe_coverage()
    assert r["total"] == len(files) and r["covered"] == want and r["invalid"] == 0


def test_recipe_coverage_of_an_empty_dir_is_null(tmp_path: Path) -> None:
    assert M.recipe_coverage(tmp_path)["coverage"] is None


# ---- report + CLI ----

def test_report_is_deterministic_and_byte_identical(usage_file: Path) -> None:
    a = M.dumps(M.report([usage_file]))
    b = M.dumps(M.report([usage_file]))
    assert a == b
    rep = json.loads(a)
    assert set(rep) >= {"schema", "prompt_cost", "escalation", "cache", "recipe_coverage", "usage_files"}
    assert rep["schema"] == M.METRICS_SCHEMA


def _cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-m", "src.cost.metrics", *args], cwd=ROOT,
                          capture_output=True, text=True, timeout=60)


def test_cli_prints_json_report(usage_file: Path) -> None:
    p = _cli(str(usage_file), "--json")
    assert p.returncode == 0, p.stderr
    rep = json.loads(p.stdout)
    assert rep["cache"]["hit_calls"] == 3 and rep["escalation"]["escalations"] == 1


def test_cli_text_output_names_every_metric(usage_file: Path) -> None:
    p = _cli(str(usage_file))
    assert p.returncode == 0, p.stderr
    for word in ("cost per prompt", "escalation rate", "cache hit rate", "recipe coverage"):
        assert word in p.stdout


def test_cli_exits_nonzero_with_the_code_when_a_prompt_is_over_the_cap(usage_file: Path) -> None:
    p = _cli(str(usage_file), "--cap", "0.005")
    assert p.returncode == M.EXIT_COST_CAP
    assert p.stderr.startswith("E_COST_CAP: ")


def test_cli_unknown_model_without_prices_fails_loudly(tmp_path: Path) -> None:
    u = tmp_path / "usage.jsonl"
    u.write_text(json.dumps({"stage": "s", "model": "fake-llm", "attempt": 1, "ok": True}) + "\n",
                 encoding="utf-8")
    p = _cli(str(u))
    assert p.returncode == 1 and p.stderr.startswith("E_PRICE_UNKNOWN: ")
    prices = tmp_path / "prices.json"
    prices.write_text(json.dumps({"fake-llm": {"input_usd_per_mtok": 1, "output_usd_per_mtok": 1}}),
                      encoding="utf-8")
    assert _cli(str(u), "--prices", str(prices)).returncode == 0


def test_cli_missing_usage_file_is_a_coded_error(tmp_path: Path) -> None:
    p = _cli(str(tmp_path / "nope.jsonl"))
    assert p.returncode == 1 and p.stderr.startswith("E_USAGE_MISSING: ")
