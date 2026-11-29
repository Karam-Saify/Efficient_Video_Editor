"""Cost and routing metrics (S-25): pure code over `usage.jsonl` rows and `recipes/`, never an LLM (I-4).

- `prompt_cost(row)`: USD for one logged API call (ADR-0019 token classes priced separately, `usage_cost`), with
  a HARD cap (ADR-0011): a call above `cap_usd` raises `CostCapExceeded` (code E_COST_CAP). The default cap is the
  ADR-0011 ceiling for a whole exported video ($0.01): no single prompt may cost more than the whole video budget.
  Callers (the LLM wrapper) can pass a tighter cap.
- `escalation_rate(rows)` (ADR-0008 / ADR-0017): a *decision* is a first attempt (attempt == 1) on a small-tier
  model; an *escalation* is a first attempt on a large-tier model. Retries (attempt > 1) are neither. Deterministic
  and cache steps make no API call, so they never appear here. usage/1 rows carry no decision id, so this is a
  count ratio, exact when every large call follows a small miss (the router rule); large calls with no small
  call in the same stage are reported as `large_without_small`, and a rate is null when there are no decisions.
- `cache_hit_rate(rows)`: share of calls with `cache_read_input_tokens > 0`, plus the cache-read token share of
  all input (same number as `summarize_usage`'s `cached_input_share`).
- `recipe_coverage(dir)`: recipes whose `unrendered()` list is empty / all recipe files (a file that fails
  `load_recipe` counts in the total as invalid, never as covered).

CLI: `python -m src.cost.metrics cache/<id>/usage.jsonl [...] [--cap USD] [--prices prices.json] [--json]`.
The JSON report is byte-identical for the same inputs (`dumps`: sorted keys, fixed rounding).
"""
from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

from src.cost.model import _count, percentile, usage_cost

METRICS_SCHEMA = "cost_metrics/1"
DEFAULT_PROMPT_CAP_USD = 0.01  # ADR-0011 ceiling per exported free video
EXIT_COST_CAP = 3

# Anthropic list prices, USD per 1M tokens: base prices as in experiments/cost_baseline.py (claude-api skill model
# table, cached 2026-11-03); explicit cache prices where the model lists its own (H-0032 log: Sonnet 5.5 read
# $0.10, Opus 5.5 read $0.20); otherwise src.cost.model's 0.1x / 1.25x defaults apply.
PRICES: dict[str, dict[str, float]] = {
    "claude-haiku-5-5": {"input_usd_per_mtok": 0.10, "output_usd_per_mtok": 0.50},
    "claude-sonnet-5-5": {"input_usd_per_mtok": 2.00, "output_usd_per_mtok": 10.00,
                          "cache_read_usd_per_mtok": 0.10, "cache_write_usd_per_mtok": 2.50},
    "claude-opus-5-5": {"input_usd_per_mtok": 4.00, "output_usd_per_mtok": 20.00,
                        "cache_read_usd_per_mtok": 0.20, "cache_write_usd_per_mtok": 5.00},
}
# Router tiers (ADR-0008): small selects + fills a recipe; large runs only on a miss.
MODEL_TIERS: dict[str, str] = {"claude-haiku-5-5": "small", "claude-sonnet-5-5": "large",
                               "claude-opus-5-5": "large"}


class MetricsError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        self.code = code
        super().__init__(f"{code}: {message}")


class CostCapExceeded(MetricsError):
    def __init__(self, cost_usd: float, cap_usd: float, row: Mapping[str, Any]) -> None:
        self.cost_usd, self.cap_usd = cost_usd, cap_usd
        super().__init__("E_COST_CAP", f"prompt cost ${cost_usd:.6f} > cap ${cap_usd:.6f} "
                         f"(stage={row.get('stage', '?')} model={row.get('model', '?')} "
                         f"attempt={row.get('attempt', '?')}; ADR-0011)")


def _check_cap(cap_usd: float | None) -> None:
    if cap_usd is not None and not cap_usd >= 0:
        raise MetricsError("E_COST_CAP_INVALID", f"cap_usd must be >= 0, got {cap_usd!r}")


def model_tier(model: str) -> str | None:
    return MODEL_TIERS.get(model)


def prompt_cost(row: Mapping[str, Any], *, prices: Mapping[str, Mapping[str, Any]] | None = None,
                cap_usd: float | None = DEFAULT_PROMPT_CAP_USD) -> float:
    """USD for one usage row; raises CostCapExceeded above `cap_usd` (None = no cap), E_PRICE_UNKNOWN if the
    row's model has no price (never a silent $0)."""
    _check_cap(cap_usd)
    table = {**PRICES, **(prices or {})}
    model = str(row.get("model", ""))
    if model not in table:
        raise MetricsError("E_PRICE_UNKNOWN", f"no price for model {model!r}; pass --prices")
    cost = usage_cost(row, table[model])
    if cap_usd is not None and cost > cap_usd:
        raise CostCapExceeded(cost, cap_usd, row)
    return cost


def _ratio(n: int, d: int) -> float | None:
    return n / d if d else None


def prompt_cost_stats(rows: Iterable[Mapping[str, Any]], *, prices: Mapping[str, Mapping[str, Any]] | None = None,
                      cap_usd: float | None = DEFAULT_PROMPT_CAP_USD) -> dict[str, Any]:
    """Per-prompt cost summary. Raises on the first row over the cap (hard cap, fail loudly)."""
    costs = [prompt_cost(r, prices=prices, cap_usd=cap_usd) for r in rows]
    return {"calls": len(costs), "total_usd": sum(costs), "cap_usd": cap_usd, "over_cap": 0,
            "mean_usd": sum(costs) / len(costs) if costs else None,
            "p50_usd": percentile(costs, 50) if costs else None,
            "p90_usd": percentile(costs, 90) if costs else None,
            "max_usd": max(costs) if costs else None}


def escalation_rate(rows: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    by: dict[str, dict[str, int]] = {}
    unknown = 0
    for r in rows:
        tier = model_tier(str(r.get("model", "")))
        if tier is None:
            unknown += 1
            continue
        if int(r.get("attempt", 1)) != 1:
            continue
        s = by.setdefault(str(r.get("stage", "?")), {"decisions": 0, "escalations": 0})
        s["decisions" if tier == "small" else "escalations"] += 1
    d = sum(s["decisions"] for s in by.values())
    e = sum(s["escalations"] for s in by.values())
    return {"decisions": d, "escalations": e, "rate": _ratio(e, d), "unknown_model_calls": unknown,
            "large_without_small": sum(s["escalations"] for s in by.values() if s["decisions"] == 0),
            "by_stage": {k: {**v, "rate": _ratio(v["escalations"], v["decisions"])} for k, v in sorted(by.items())}}


def cache_hit_rate(rows: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    calls = hits = read = total_in = 0
    for r in rows:
        n_read = _count(r, "cache_read_input_tokens")
        calls += 1
        hits += n_read > 0
        read += n_read
        total_in += n_read + _count(r, "input_tokens") + _count(r, "cache_creation_input_tokens")
    return {"calls": calls, "hit_calls": hits, "hit_rate": _ratio(hits, calls),
            "cache_read_input_tokens": read, "input_tokens_all": total_in,
            "cache_read_token_share": (read / total_in if total_in else 0.0) if calls else None}


def recipe_coverage(recipes_dir: Path | None = None) -> dict[str, Any]:
    from src.recipes import RECIPES_DIR, RecipeError, load_recipe, unrendered

    d = RECIPES_DIR if recipes_dir is None else recipes_dir
    covered: list[str] = []
    uncovered: dict[str, list[str]] = {}
    invalid: dict[str, str] = {}
    files = sorted(d.glob("*.json"))
    for f in files:
        try:
            recipe = load_recipe(f)
        except (RecipeError, ValueError, OSError) as e:
            invalid[f.name] = str(e)[:200]
            continue
        unr = [u["field"] for u in unrendered(recipe)]
        if unr:
            uncovered[recipe["id"]] = unr
        else:
            covered.append(recipe["id"])
    return {"total": len(files), "covered": len(covered), "invalid": len(invalid),
            "coverage": _ratio(len(covered), len(files)), "covered_ids": sorted(covered),
            "uncovered": dict(sorted(uncovered.items())), "invalid_files": dict(sorted(invalid.items()))}


def _read_rows(paths: Sequence[Path]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for p in paths:
        if not p.is_file():
            raise MetricsError("E_USAGE_MISSING", f"no usage file {p}")
        for i, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if ln.strip():
                try:
                    rows.append(json.loads(ln))
                except json.JSONDecodeError as e:
                    raise MetricsError("E_USAGE_JSON", f"{p}:{i}: {e.msg}") from e
    return rows


def report(usage_paths: Sequence[Path], *, prices: Mapping[str, Mapping[str, Any]] | None = None,
           cap_usd: float | None = DEFAULT_PROMPT_CAP_USD, recipes_dir: Path | None = None) -> dict[str, Any]:
    rows = _read_rows(usage_paths)
    return {"schema": METRICS_SCHEMA, "usage_files": [str(p) for p in usage_paths],
            "prompt_cost": prompt_cost_stats(rows, prices=prices, cap_usd=cap_usd),
            "escalation": escalation_rate(rows), "cache": cache_hit_rate(rows),
            "recipe_coverage": recipe_coverage(recipes_dir)}


def _round(o: Any) -> Any:
    if isinstance(o, float):
        return round(o, 9)
    if isinstance(o, dict):
        return {k: _round(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_round(v) for v in o]
    return o


def dumps(rep: Mapping[str, Any]) -> str:
    return json.dumps(_round(rep), ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def _pct(x: float | None) -> str:
    return "n/a" if x is None else f"{x * 100:.1f} %"


def _usd(x: float | None) -> str:
    return "n/a" if x is None else f"${x:.6f}"


def render_text(rep: Mapping[str, Any]) -> str:
    c, e, h, r = rep["prompt_cost"], rep["escalation"], rep["cache"], rep["recipe_coverage"]
    cap = "none" if c["cap_usd"] is None else _usd(c["cap_usd"])
    return "\n".join([
        f"cost per prompt: calls {c['calls']}, mean {_usd(c['mean_usd'])}, p90 {_usd(c['p90_usd'])}, "
        f"max {_usd(c['max_usd'])}, total {_usd(c['total_usd'])}, hard cap {cap} (none over)",
        f"escalation rate: {_pct(e['rate'])} ({e['escalations']} large / {e['decisions']} small decisions; "
        f"large without small {e['large_without_small']}; unknown-model calls {e['unknown_model_calls']})",
        f"cache hit rate: {_pct(h['hit_rate'])} of calls ({h['hit_calls']}/{h['calls']}); "
        f"cache-read token share {_pct(h['cache_read_token_share'])}",
        f"recipe coverage: {_pct(r['coverage'])} ({r['covered']}/{r['total']} recipes fully rendered; "
        f"invalid {r['invalid']})",
    ]) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m src.cost.metrics", description=__doc__.splitlines()[0])
    ap.add_argument("usage", nargs="+", type=Path, help="one or more usage.jsonl files")
    ap.add_argument("--cap", type=float, default=DEFAULT_PROMPT_CAP_USD, help="hard cap USD per prompt")
    ap.add_argument("--prices", type=Path, help="JSON {model_id: {input_usd_per_mtok, output_usd_per_mtok, ...}}")
    ap.add_argument("--recipes", type=Path, help="recipes dir (default: recipes/)")
    ap.add_argument("--json", action="store_true", help="print the JSON report")
    a = ap.parse_args(argv)
    try:
        prices = json.loads(a.prices.read_text(encoding="utf-8")) if a.prices else None
        rep = report(a.usage, prices=prices, cap_usd=a.cap, recipes_dir=a.recipes)
    except CostCapExceeded as e:
        sys.stderr.write(f"{e}\n")
        return EXIT_COST_CAP
    except (MetricsError, OSError) as e:
        sys.stderr.write(f"{e}\n" if isinstance(e, MetricsError) else f"E_IO: {e}\n")
        return 1
    sys.stdout.write(dumps(rep) if a.json else render_text(rep))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
