"""Run every Step 0 measurement and record it (H-0051, ADR-0030 rules 1 and 4).

    python -m bench.run_all --experiment baseline            # real test set: bench/testset, bench/hyp, ...
    python -m bench.run_all --experiment smoke               # synthetic fixture: bench/fixtures/smoke
    python -m bench.run_all --experiment smoke --from-cache "cache/<video_id>"   # + latency/cost of a real run

<root> layout (root = bench/ by default, bench/fixtures/smoke for --experiment smoke):
  testset/{MANIFEST.csv, LABELS_dev.csv, LABELS_heldout.csv, FROZEN.sha256, clips/}   hyp/<system>/<clip_id>.json
  competitors/<tool>/<clip_id>.srt                             runs/*.jsonl (latency_cost run records)

Order: (0) `--split heldout` needs env VAC_HELDOUT_OK=1 (Assurance-only, ADR-0030 Addendum 1; default split = dev),
(1) verify the frozen test-set hash, (2) refuse an empty/invalid LABELS_<split>.csv, (3) ASR WER/CER, (4) direction,
(5) latency/cost, (6) print the KPI table and write bench/results/<date>_<experiment>.json (sorted keys, so the same
inputs at the same commit give byte-identical files). Any refusal exits non-zero and writes nothing.
A held-out run prints the row to append to data/heldout/ACCESS_LOG.md (the script never edits data/heldout/).

WER ratio vs CapCut (H-0053 F2): `asr_eval.paired_ratio` over clips evaluated for both systems, a missing hypothesis
scored as WER 1.0; FAIL whenever coverage (`wer_ratio_coverage`) < 100 %.

Custody (H-0053, the repo is PUBLIC): the committed results JSON keeps ids, counts and metrics only. Any caption or
transcript text (PRIVATE_KEYS, e.g. direction `incorrect_lines`) is moved to <out-dir>/private/<date>_<experiment>.json,
which is git-ignored. `public_result` checks the public result against PUBLIC_STRING_PATHS (an allowlist) and refuses
any other string value, Latin or Arabic.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from bench import asr_eval, compute, direction_eval, latency_cost
from bench.testset.freeze import FreezeMismatch, verify

BENCH = Path(__file__).resolve().parent
REPO = BENCH.parent
SMOKE_ROOT = BENCH / "fixtures" / "smoke"
REFERENCE_COMPETITOR = "capcut"
TARGETS = {  # ADR-0030 / H-0051 brief; the comparison is done in code
    "wer_ratio_vs_capcut": ("<=", 0.5), "fix_time_s": ("note", "-50% vs CapCut"), "direction_pct": (">=", 95.0),
    "upload_to_export_s_p90": ("<=", 90.0), "cost_per_export_usd_p90": ("<=", 0.01),
    "export_success_rate": (">=", 0.98), "wer_ratio_coverage": (">=", 1.0),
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


LATENCY_KPIS = ("upload_to_export_s_p50", "upload_to_export_s_p90", "preview_s_p50")


def kpi_rows(asr: dict[str, Any], direction: dict[str, Any], lc: dict[str, Any], *,
             latency_valid: bool = False) -> list[dict[str, Any]]:
    """Latency rows from a host other than the target CPU server are model-comparison info, never PASS/FAIL."""
    tags = {(t["system"], t["tag"]): t for t in asr["tags"]}
    ours, ref = tags.get(("ours", "ALL"), {}), tags.get((REFERENCE_COMPETITOR, "ALL"), {})
    paired = asr.get("paired_vs_capcut") or asr_eval.paired_ratio(asr["clips"], "ours", REFERENCE_COMPETITOR)
    rows: list[tuple[str, Any]] = [
        ("wer_ours", ours.get("wer")), (f"wer_{REFERENCE_COMPETITOR}", ref.get("wer")),
        ("wer_ratio_vs_capcut", paired["ratio"]), ("wer_ratio_coverage", paired["coverage"]),
        ("cer_ours", ours.get("cer")),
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
    def status(k: str, v: Any) -> str:
        if k in LATENCY_KPIS and v is not None and not latency_valid:
            return "info: not target server"
        if k == "wer_ratio_vs_capcut" and v is not None and (paired["coverage"] or 0.0) < 1.0:
            return "FAIL"  # F2: an incomplete pairing never passes, whatever the value
        return _check(k, v)
    return [{"kpi": k, "value": v, "status": status(k, v)} for k, v in rows]


def print_table(res: dict[str, Any]) -> None:
    print(f"experiment={res['experiment']} split={res['split']} git={res['git_sha'][:10]}"
          f"{' (dirty)' if res['git_dirty'] else ''} testset={res['testset_hash'][:12]}")
    h = res["hardware"]
    print(f"hardware: device={h['device']}/{h['compute_type']} gpu={h['gpu_name']} cpu={h['cpu_model']} "
          f"cores={h['cpu_cores']} ram_gb={h['ram_gb']} latency_valid_for_kpi={h['latency_valid_for_kpi']}")
    print(f"{'KPI':32} {'value':>14}  status")
    for r in res["kpis"]:
        v = r["value"]
        s = "not measured" if v is None else (f"{v:.4f}" if isinstance(v, float) else str(v))
        print(f"{r['kpi']:32} {s:>14}  {r['status']}")


RECORDED = re.compile(r"^(baseline|R\d)")  # experiments whose results are recorded as evidence


def needs_clean_tree(experiment: str) -> bool:
    """Baseline and R1..R8 results are evidence, so the code that made them must be a commit (H-0053 F5)."""
    return bool(RECORDED.match(experiment))


def run(root: Path, experiment: str, *, split: str, from_cache: Sequence[Path], date: str,
        testset: Path | None = None, systems: Sequence[str] | None = None, device: str = "cpu",
        compute_type: str = "int8") -> dict[str, Any]:
    testset = testset or root / "testset"
    if needs_clean_tree(experiment) and _git("status", "--porcelain"):
        raise SystemExit(f"run_all refused: experiment {experiment!r} needs a clean git tree (H-0053 F5); "
                         "commit or stash first")
    hw = compute.hardware(device, compute_type)
    try:
        asr_eval.require_split_access(split)  # held-out: Assurance-only, before anything is read
        thash = verify(testset)
        asr_eval.read_labels(testset, split)  # refuses an empty or invalid label file before any scoring
        asr = asr_eval.evaluate(testset, root / "hyp", root / "competitors", split=split, systems=systems)
    except (FreezeMismatch, ValueError, FileNotFoundError) as e:
        raise SystemExit(f"run_all refused: {e}") from e
    for r in asr["clips"]:
        if "hypothesis" in r:
            r["hypothesis"] = Path(r["hypothesis"]).relative_to(root).as_posix()
    asr["paired_vs_capcut"] = asr_eval.paired_ratio(asr["clips"], "ours", REFERENCE_COMPETITOR)
    direction = direction_by_system(root, asr)
    runs = latency_cost.read_runs((root / "runs").glob("*.jsonl")) if (root / "runs").is_dir() else []
    runs += [latency_cost.from_cache(c) for c in from_cache]
    lc = latency_cost.summarize(runs)
    return {"experiment": experiment, "date": date, "git_sha": _git("rev-parse", "HEAD"),
            "git_dirty": bool(_git("status", "--porcelain")), "testset_hash": thash, "split": split, "hardware": hw,
            "latency_valid_for_kpi": hw["latency_valid_for_kpi"],
            "asr": asr, "direction": direction, "latency_cost": {**lc, "runs": runs},
            "kpis": kpi_rows(asr, direction, lc, latency_valid=hw["latency_valid_for_kpi"])}


PRIVATE_KEYS = ("incorrect_lines",)
# Allowlist (H-0053 Re-review 1, Operator decision): the ONLY paths in a public result that may hold a string.
# Strings are ids, names, statuses, hashes, hardware and code-built labels; never clip or caption text. A new string
# field must be added here on purpose (and reviewed); anything else is refused. `<system>` = any direction system key.
PUBLIC_STRING_PATHS = frozenset({
    "experiment", "date", "git_sha", "testset_hash", "split",
    "hardware.compute_type", "hardware.cpu_model", "hardware.device", "hardware.gpu_name",
    "asr.split", "asr.clips[].clip_id", "asr.clips[].hypothesis", "asr.clips[].status", "asr.clips[].system",
    "asr.clips[].tag", "asr.tags[].system", "asr.tags[].tag",
    "asr.paired_vs_capcut.missing.ours[]", "asr.paired_vs_capcut.missing.capcut[]",
    "asr.paired_vs_capcut.reference", "asr.paired_vs_capcut.system",
    "kpis[].kpi", "kpis[].status",
    "latency_cost.runs[].clip_id", "latency_cost.runs[].cost_scope", "latency_cost.runs[].source",
})
_KEY = re.compile(r"^[A-Za-z0-9_.\-]{1,64}$")  # every dict key: ASCII identifier-like, so no text hides in keys


def _public_violations(o: Any, path: str = "") -> list[str]:
    """Paths holding a string outside PUBLIC_STRING_PATHS, or a non-identifier dict key."""
    bad: list[str] = []
    if isinstance(o, dict):
        for k, v in o.items():
            if not isinstance(k, str) or not _KEY.match(k):
                bad.append(f"{path}.<key {k!r}>")
                continue
            seg = "<system>" if path == "direction" else k
            bad += _public_violations(v, f"{path}.{seg}" if path else seg)
    elif isinstance(o, list):
        for v in o:
            bad += _public_violations(v, f"{path}[]")
    elif isinstance(o, str) and path not in PUBLIC_STRING_PATHS:
        bad.append(path)
    return bad


def public_result(res: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """(committable result without text, private text keyed by section/system). H-0053 custody rule: the public
    result is checked against an ALLOWLIST of string paths; any other string (Latin or Arabic) is refused."""
    pub = json.loads(json.dumps(res))
    private: dict[str, Any] = {"experiment": res["experiment"], "date": res["date"], "direction": {}}
    for system, d in pub.get("direction", {}).items():
        private["direction"][system] = {k: d.pop(k) for k in PRIVATE_KEYS if k in d}
    bad = _public_violations(pub)
    if bad:
        raise SystemExit(f"run_all refused: string outside the public allowlist (H-0053 custody): {sorted(set(bad))}")
    return pub, private


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--experiment", required=True, help="e.g. baseline, smoke, R1-...")
    ap.add_argument("--root", type=Path, help="default: bench/ (bench/fixtures/smoke for --experiment smoke)")
    ap.add_argument("--split", choices=asr_eval.SPLITS, default="dev",
                    help=f"heldout: Assurance-only, needs {asr_eval.HELDOUT_ENV}=1 and an ACCESS_LOG row")
    ap.add_argument("--from-cache", type=Path, nargs="*", default=[], help="cache/<video_id> dirs for latency/cost")
    ap.add_argument("--out-dir", type=Path, default=BENCH / "results")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--testset", type=Path, help="default: <root>/testset; for non-smoke runs $VAC_TESTSET_DIR wins")
    ap.add_argument("--systems", nargs="*", default=None, help="e.g. ours whisper-large-v3 capcut (default: all)")
    compute.add_compute_args(ap)
    return ap


def main(argv: Sequence[str] | None = None) -> Path:
    a = compute.resolve(build_parser().parse_args(argv))
    root = (a.root or (SMOKE_ROOT if a.experiment == "smoke" else BENCH)).resolve()
    testset = a.testset or (root / "testset" if a.experiment == "smoke" or a.root else compute.testset_dir())
    res = run(root, a.experiment, split=a.split, from_cache=a.from_cache, date=a.date, testset=testset,
              systems=a.systems, device=a.device, compute_type=a.compute_type)
    print_table(res)
    a.out_dir.mkdir(parents=True, exist_ok=True)
    pub, private = public_result(res)
    priv = a.out_dir / "private" / f"{a.date}_{a.experiment}.json"
    priv.parent.mkdir(parents=True, exist_ok=True)
    priv.write_text(json.dumps(private, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    out = a.out_dir / f"{a.date}_{a.experiment}.json"
    out.write_text(json.dumps(pub, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {out} (text: {priv}, git-ignored)")
    if a.split == "heldout":
        print("Append this row to data/heldout/ACCESS_LOG.md (ADR-0030 Addendum 1):")
        print(access_log_row(res, out))
    return out


def access_log_row(res: dict[str, Any], out: Path) -> str:
    """Date | Gate | Purpose | Commands | By (the columns of data/heldout/ACCESS_LOG.md)."""
    try:
        shown = out.resolve().relative_to(REPO).as_posix()
    except ValueError:
        shown = out.as_posix()
    return (f"| {res['date']} | {res['experiment']} | held-out scored run | `python -m bench.run_all --experiment "
            f"{res['experiment']} --split heldout` at git {res['git_sha']}{' (dirty)' if res['git_dirty'] else ''}, "
            f"testset {res['testset_hash']}, results {shown} | assurance-lead |")


if __name__ == "__main__":
    main()
