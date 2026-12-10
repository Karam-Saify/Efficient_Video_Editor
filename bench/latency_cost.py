"""Latency, cost, tokens and success rate per export (H-0051, ADR-0030), p50/p90.

Input: run records, one JSON object per export attempt (JSONL files under <root>/runs/, or built from a pipeline
cache directory by `from_cache`):
  {"clip_id": str, "ok": bool, "upload_to_export_s": float|null, "preview_s": float|null,
   "cost_usd": float|null, "ai_tokens": int|null, "source": str}
`source` is one of SOURCES and `clip_id` an id, never a title or caption text (public repo, H-0055 N2; enforced
by bench.run_all.public_result).
null means NOT MEASURED and is never replaced by 0.

Summary (`summarize`):
- success_rate = ok attempts / all attempts.
- upload_to_export_s, preview_s, cost_usd, ai_tokens: n, p50 (median), p90 (nearest rank, src.cost.model.percentile)
  over SUCCESSFUL attempts that have a value.
- cost_per_success_usd = total cost of ALL attempts (failed ones included) / successful attempts (ADR-0015 metric);
  null if any attempt has no cost or nothing succeeded.

`from_cache(cache/<video_id>)` (CLI pipeline, measured by src.cost.meter into timings.json):
- clip_id = the video_id's hex hash suffix (`<title>-<hash>` -> `<hash>`); the title is never published (H-0055 N2).
- upload_to_export_s = sum of wall_s over the stages present among ingest, scenes_keyframes, edit, render
  (sequential CLI run; it is NOT the Studio upload->export wall clock, see `source`).
- ok = a render stage exists. preview_s = null (the CLI has no preview).
- cost_usd = compute cost of those stages (src.cost.model.compute_cost with the docs/COST_BASELINE.md §2
  assumptions); storage and LLM dollars are excluded and `cost_scope` says so.
- ai_tokens = sum of the four token classes in usage.jsonl; 0 when the file is absent (ADR-0019: every LLM call
  is logged, so no file means no LLM call in that run).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
from collections.abc import Iterable, Mapping, Sequence
from functools import cache
from pathlib import Path
from typing import Any

from bench import compute
from src.cost.model import TOKEN_CLASSES, compute_cost, percentile

ROOT = Path(__file__).resolve().parents[1]
CLI_STAGES = ("ingest", "scenes_keyframes", "edit", "render")
SOURCES = ("synthetic fixture", "cache timings.json")  # fixed vocabulary of run-record sources (H-0055 N2)
_HASH_SUFFIX = re.compile(r"-([0-9a-f]{6,64})$")


def cache_hash(cache_dir: Path) -> str:
    """The video_id hash suffix of a cache dir name; the title part may be clip-derived text, so it is dropped."""
    m = _HASH_SUFFIX.search(cache_dir.name)
    if not m:
        raise ValueError(f"cache dir name has no '-<hex hash>' video_id suffix: {cache_dir.name!r}")
    return m.group(1)
METRICS = ("upload_to_export_s", "preview_s", "cost_usd", "ai_tokens")


@cache
def cost_assumptions() -> dict[str, Any]:
    """The H-0027 assumptions (one source of truth: experiments/cost_baseline.py, cited in docs/COST_BASELINE.md)."""
    spec = importlib.util.spec_from_file_location("_cost_baseline", ROOT / "experiments" / "cost_baseline.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return dict(mod.ASSUMPTIONS)


def _dist(xs: list[float]) -> dict[str, Any]:
    if not xs:
        return {"n": 0, "p50": None, "p90": None}
    return {"n": len(xs), "p50": percentile(xs, 50), "p90": percentile(xs, 90)}


def summarize(records: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    recs = list(records)
    ok = [r for r in recs if r["ok"]]
    out: dict[str, Any] = {"exports_total": len(recs), "exports_ok": len(ok),
                           "success_rate": len(ok) / len(recs) if recs else None}
    for m in METRICS:
        out[m] = _dist([float(r[m]) for r in ok if r.get(m) is not None])
    costs = [r.get("cost_usd") for r in recs]
    out["cost_per_success_usd"] = (sum(costs) / len(ok)) if ok and all(c is not None for c in costs) else None
    return out


def read_runs(paths: Iterable[Path]) -> list[dict[str, Any]]:
    recs = []
    for p in sorted(paths):
        for i, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if not ln.strip():
                continue
            r = json.loads(ln)
            if "clip_id" not in r or not isinstance(r.get("ok"), bool):
                raise ValueError(f"{p}:{i}: run record needs clip_id and boolean ok")
            recs.append(r)
    return recs


def from_cache(cache_dir: Path) -> dict[str, Any]:
    t = json.loads((cache_dir / "timings.json").read_text(encoding="utf-8"))
    stages = {k: v for k, v in t["stages"].items() if k in CLI_STAGES}
    a = cost_assumptions()
    usage = cache_dir / "usage.jsonl"
    tokens = 0
    if usage.is_file():
        for ln in usage.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                row = json.loads(ln)
                tokens += sum(int(row.get(k, 0) or 0) for k in TOKEN_CLASSES)
    return {"clip_id": cache_hash(cache_dir), "ok": "render" in stages,
            "upload_to_export_s": round(sum(float(v["wall_s"]) for v in stages.values()), 3),
            "preview_s": None,
            "cost_usd": round(sum(compute_cost(v, a) for v in stages.values()), 6),
            "cost_scope": "compute only (" + "+".join(sorted(stages)) + "); storage and LLM $ excluded",
            "ai_tokens": tokens, "source": "cache timings.json"}


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", type=Path, nargs="*", default=[])
    ap.add_argument("--from-cache", type=Path, nargs="*", default=[])
    compute.add_compute_args(ap)
    return ap


def main(argv: Sequence[str] | None = None) -> None:
    a = compute.resolve(build_parser().parse_args(argv))
    recs = read_runs(a.runs) + [from_cache(c) for c in a.from_cache]
    print(json.dumps({**summarize(recs), "hardware": compute.hardware(a.device, a.compute_type)}, indent=1))


if __name__ == "__main__":
    main()
