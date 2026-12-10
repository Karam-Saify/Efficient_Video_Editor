"""Run every Step 0 measurement and record it (H-0051, ADR-0030 rules 1 and 4).

    python -m bench.run_all --experiment baseline            # real test set: bench/testset, bench/hyp, ...
    python -m bench.run_all --experiment smoke               # synthetic fixture: bench/fixtures/smoke
    python -m bench.run_all --experiment smoke --from-cache "cache/<video_id>"   # + latency/cost of a real run

<root> layout (root = bench/ by default, bench/fixtures/smoke for --experiment smoke):
  testset/{MANIFEST.csv, LABELS.csv, FROZEN.sha256, clips/}   hyp/<system>/<clip_id>.json
  competitors/<tool>/<clip_id>.srt                             runs/*.jsonl (latency_cost run records)

Order: (1) verify the frozen test-set hash, (2) refuse an empty LABELS.csv, (3) ASR WER/CER, (4) caption direction,
(5) latency/cost, (6) print the KPI table and write bench/results/<date>_<experiment>.json (sorted keys, so the same
inputs at the same commit give byte-identical files). Any refusal exits non-zero and writes nothing.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from bench import asr_eval, direction_eval, latency_cost
from bench.testset.freeze import FreezeMismatch, verify

BENCH = Path(__file__).resolve().parent
REPO = BENCH.parent
SMOKE_ROOT = BENCH / "fixtures" / "smoke"
REFERENCE_COMPETITOR = "capcut"
TARGETS = {  # ADR-0030 / H-0051 brief; the comparison is done in code
    "wer_ratio_vs_capcut": ("<=", 0.5), "fix_time_s": ("note", "-50% vs CapCut"), "direction_pct": (">=", 95.0),
    "upload_to_export_s_p90": ("<=", 90.0), "cost_per_export_usd_p90": ("<=", 0.01),
    "export_success_rate": (">=", 0.98),
}


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()


def caption_lines(path: Path) -> list[str]:
    """Lines as they would be shown: our caption grouping when word timings exist, else SRT cues / segments."""
    if path.suffix == ".json":
        t = json.loads(path.read_text(encoding="utf-8"))
        if all(s.get("words") for s in t["segments"]) and t["segments"]:
            from src.captions import caption_track
            end_ms = round(max(s["end"] for s in t["segments"]) * 1000) + 1
            caps = caption_track(t, [{"source": "s", "in_ms": 0, "out_ms": end_ms}], "s")
            return [c["text"] for c in caps]
    return asr_eval.hypothesis_lines(path)


def direction_by_system(root: Path, asr: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for system in dict.fromkeys(r["system"] for r in asr["clips"]):
        lines: list[str] = []
        for r in asr["clips"]:
            if r["system"] == system and r["status"] == "ok":
                lines += caption_lines(root / r["hypothesis"])
        res = direction_eval.evaluate_lines(lines)
        out[system] = {k: v for k, v in res.items() if k != "rows"}
        out[system]["incorrect_lines"] = [x["line"] for x in res["rows"] if x["mixed"] and not x["correct"]]
    return out


def _check(kpi: str, value: Any) -> str:
    op, target = TARGETS.get(kpi, ("note", None))
    if value is None:
        return "not measured"
    if op == "<=":
        return "PASS" if value <= target else "FAIL"
    if op == ">=":
        return "PASS" if value >= target else "FAIL"
    return "-"


def kpi_rows(asr: dict[str, Any], direction: dict[str, Any], lc: dict[str, Any]) -> list[dict[str, Any]]:
    tags = {(t["system"], t["tag"]): t for t in asr["tags"]}
    ours, ref = tags.get(("ours", "ALL"), {}), tags.get((REFERENCE_COMPETITOR, "ALL"), {})
    ratio = (ours["wer"] / ref["wer"]) if ours.get("wer") is not None and ref.get("wer") else None
    rows: list[tuple[str, Any]] = [
        ("wer_ours", ours.get("wer")), (f"wer_{REFERENCE_COMPETITOR}", ref.get("wer")),
        ("wer_ratio_vs_capcut", ratio), ("cer_ours", ours.get("cer")),
        *[(f"wer_ours[{tag}]", tags.get(("ours", tag), {}).get("wer")) for tag in asr_eval.TAGS],
        ("direction_pct", direction.get("ours", {}).get("pct_correct")),
        (f"direction_pct[{REFERENCE_COMPETITOR}]", direction.get(REFERENCE_COMPETITOR, {}).get("pct_correct")),
        ("fix_time_s", None),
        ("upload_to_export_s_p50", lc["upload_to_export_s"]["p50"]),
        ("upload_to_export_s_p90", lc["upload_to_export_s"]["p90"]),
        ("preview_s_p50", lc["preview_s"]["p50"]),
        ("cost_per_export_usd_p90", lc["cost_usd"]["p90"]),
        ("cost_per_success_usd", lc["cost_per_success_usd"]),
        ("ai_tokens_per_export_p50", lc["ai_tokens"]["p50"]),
        ("export_success_rate", lc["success_rate"]),
    ]
    return [{"kpi": k, "value": v, "status": _check(k, v)} for k, v in rows]


def print_table(res: dict[str, Any]) -> None:
    print(f"experiment={res['experiment']} split={res['split']} git={res['git_sha'][:10]}"
          f"{' (dirty)' if res['git_dirty'] else ''} testset={res['testset_hash'][:12]}")
    print(f"{'KPI':32} {'value':>14}  status")
    for r in res["kpis"]:
        v = r["value"]
        s = "not measured" if v is None else (f"{v:.4f}" if isinstance(v, float) else str(v))
        print(f"{r['kpi']:32} {s:>14}  {r['status']}")


def run(root: Path, experiment: str, *, split: str, from_cache: Sequence[Path], date: str) -> dict[str, Any]:
    testset = root / "testset"
    try:
        thash = verify(testset)
        asr_eval.read_labels(testset)  # refuses an empty LABELS.csv before any scoring
        asr = asr_eval.evaluate(testset, root / "hyp", root / "competitors", split=split)
    except (FreezeMismatch, ValueError, FileNotFoundError) as e:
        raise SystemExit(f"run_all refused: {e}") from e
    for r in asr["clips"]:
        if "hypothesis" in r:
            r["hypothesis"] = Path(r["hypothesis"]).relative_to(root).as_posix()
    direction = direction_by_system(root, asr)
    runs = latency_cost.read_runs((root / "runs").glob("*.jsonl")) if (root / "runs").is_dir() else []
    runs += [latency_cost.from_cache(c) for c in from_cache]
    lc = latency_cost.summarize(runs)
    return {"experiment": experiment, "date": date, "git_sha": _git("rev-parse", "HEAD"),
            "git_dirty": bool(_git("status", "--porcelain")), "testset_hash": thash, "split": split,
            "asr": asr, "direction": direction, "latency_cost": {**lc, "runs": runs},
            "kpis": kpi_rows(asr, direction, lc)}


def main(argv: Sequence[str] | None = None) -> Path:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--experiment", required=True, help="e.g. baseline, smoke, R1-...")
    ap.add_argument("--root", type=Path, help="default: bench/ (bench/fixtures/smoke for --experiment smoke)")
    ap.add_argument("--split", choices=asr_eval.SPLITS, default="heldout")
    ap.add_argument("--from-cache", type=Path, nargs="*", default=[], help="cache/<video_id> dirs for latency/cost")
    ap.add_argument("--out-dir", type=Path, default=BENCH / "results")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    a = ap.parse_args(argv)
    root = a.root or (SMOKE_ROOT if a.experiment == "smoke" else BENCH)
    res = run(root.resolve(), a.experiment, split=a.split, from_cache=a.from_cache, date=a.date)
    print_table(res)
    a.out_dir.mkdir(parents=True, exist_ok=True)
    out = a.out_dir / f"{a.date}_{a.experiment}.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {out}")
    return out


if __name__ == "__main__":
    main()
