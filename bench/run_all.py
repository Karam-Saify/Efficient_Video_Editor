"""Run every Step 0 measurement and record it (H-0051, ADR-0030 rules 1 and 4).

    python -m bench.run_all --experiment baseline            # real test set: bench/testset, bench/hyp, ...
    python -m bench.run_all --experiment smoke               # synthetic fixture: bench/fixtures/smoke
    python -m bench.run_all --experiment smoke --from-cache "cache/<video_id>"   # + latency/cost of a real run

<root> layout (root = bench/ by default, bench/fixtures/smoke for --experiment smoke):
  testset/{MANIFEST.csv, LABELS_dev.csv, LABELS_heldout.csv, FROZEN.sha256, clips/}   hyp/<system>/<clip_id>.json
  competitors/<tool>/<clip_id>.srt                             runs/*.jsonl (latency_cost run records)

Order: (0) `--split heldout` needs env VAC_HELDOUT_OK=1 AND the test set from $VAC_TESTSET_DIR, resolved outside the
repo (Assurance-only custody dir, ADR-0030 Addendum 1, H-0055 N1(a); default split = dev); a test set inside the repo
must be dev-only (N1(b)),
(1) verify the frozen test-set hash, (2) refuse an empty/invalid LABELS_<split>.csv, (3) ASR WER/CER, (4) direction,
(5) latency/cost, (6) print the KPI table and write bench/results/<date>_<experiment>.json (sorted keys, so the same
inputs at the same commit give byte-identical files). Any refusal exits non-zero and writes nothing.
A held-out run prints the row to append to data/heldout/ACCESS_LOG.md (the script never edits data/heldout/).

WER ratio vs CapCut (H-0053 F2): `asr_eval.paired_ratio` over clips evaluated for both systems, a missing hypothesis
scored as WER 1.0; FAIL whenever coverage (`wer_ratio_coverage`) < 100 %.

Custody (H-0053, the repo is PUBLIC): the committed results JSON keeps ids, counts and metrics only. Any caption or
transcript text (PRIVATE_KEYS, e.g. direction `incorrect_lines`) is moved to <out-dir>/private/<date>_<experiment>.json,
which is git-ignored. `public_result` checks the public result against PUBLIC_STRING_PATHS (an allowlist of paths,
each with a value rule: id regex, hex hash, enum or fixed vocabulary, H-0055 N2) and refuses any other string value,
Latin or Arabic; every dict key must be a known field name or a known system name.

Dirty tree (H-0053 F5, H-0055 N3): deny by default. Only `smoke` and `dev-*` experiments may run on a dirty tree.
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


def needs_clean_tree(experiment: str) -> bool:
    """Deny by default (H-0055 N3): any result may be read as evidence, so the code that made it must be a commit.
    Only `smoke` and an explicit `dev-` prefix may run on a dirty tree."""
    return not (experiment == "smoke" or experiment.startswith("dev-"))


def run(root: Path, experiment: str, *, split: str, from_cache: Sequence[Path], date: str,
        testset: Path | None = None, systems: Sequence[str] | None = None, device: str = "cpu",
        compute_type: str = "int8") -> dict[str, Any]:
    testset = testset or root / "testset"
    if needs_clean_tree(experiment) and _git("status", "--porcelain"):
        raise SystemExit(f"run_all refused: experiment {experiment!r} needs a clean git tree (H-0053 F5); "
                         "commit or stash first")
    hw = compute.hardware(device, compute_type)
    try:
        asr_eval.require_split_access(split, testset)  # held-out: Assurance-only custody dir, before any read
        thash = verify(testset)
        asr_eval.require_dev_only(testset)  # an in-repo test set holds no held-out data (N1(b))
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
    try:
        runs += [latency_cost.from_cache(c) for c in from_cache]
    except ValueError as e:
        raise SystemExit(f"run_all refused: {e}") from e
    lc = latency_cost.summarize(runs)
    return {"experiment": experiment, "date": date, "git_sha": _git("rev-parse", "HEAD"),
            "git_dirty": bool(_git("status", "--porcelain")), "testset_hash": thash, "split": split, "hardware": hw,
            "latency_valid_for_kpi": hw["latency_valid_for_kpi"],
            "asr": asr, "direction": direction, "latency_cost": {**lc, "runs": runs},
            "kpis": kpi_rows(asr, direction, lc, latency_valid=hw["latency_valid_for_kpi"])}


PRIVATE_KEYS = ("incorrect_lines",)
# Allowlist (H-0053 Re-review 1, Operator decision; value rules H-0055 N2): the ONLY paths in a public result that may
# hold a string, each with the rule its value must match. Strings are ids, names, statuses, hashes, hardware and
# code-built labels; never clip or caption text. A new string field is added here on purpose (and reviewed).
_ID = re.compile(r"^[a-z0-9][a-z0-9_.\-]{0,39}$")
_EXPERIMENT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.\-]{0,39}$")
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_HEX40, _HEX64 = re.compile(r"^[0-9a-f]{40}$"), re.compile(r"^[0-9a-f]{64}$")
_HW = re.compile(r"^[\x20-\x7e]{1,96}$")  # hardware strings as the OS reports them: printable ASCII only
_SYS = "|".join(re.escape(x) for x in asr_eval.KNOWN_SYSTEMS)
_HYP = re.compile(rf"^(hyp|competitors)/({_SYS})/[a-z0-9][a-z0-9_.\-]{{0,39}}\.(json|srt|txt)$")
_COST_SCOPE = re.compile(r"^compute only \(([a-z_]+(\+[a-z_]+)*)?\); storage and LLM \$ excluded$")
KPI_NAMES = frozenset({
    "wer_ours", f"wer_{REFERENCE_COMPETITOR}", "wer_ratio_vs_capcut", "wer_ratio_coverage", "cer_ours",
    *[f"wer_ours[{t}]" for t in asr_eval.TAGS], "direction_pct", f"direction_pct[{REFERENCE_COMPETITOR}]",
    "fix_time_s", *LATENCY_KPIS, "cost_per_export_usd_p90", "cost_per_success_usd", "ai_tokens_per_export_p50",
    "export_success_rate"})
KPI_STATUSES = frozenset({"PASS", "FAIL", "-", "not measured", "info: not target server"})


def _cost_scope_ok(v: str) -> bool:
    m = _COST_SCOPE.match(v)
    return bool(m) and all(x in latency_cost.CLI_STAGES for x in (m.group(1) or "").split("+") if x)


PUBLIC_STRING_PATHS: dict[str, Any] = {
    "experiment": _EXPERIMENT, "date": _DATE, "git_sha": _HEX40, "testset_hash": _HEX64,
    "split": asr_eval.SPLITS, "asr.split": asr_eval.SPLITS,
    "hardware.compute_type": ("int8", "int8_float16", "int16", "float16", "bfloat16", "float32", "default", "auto"),
    "hardware.cpu_model": _HW, "hardware.device": tuple(compute.DEFAULT_COMPUTE), "hardware.gpu_name": _HW,
    "asr.clips[].clip_id": _ID, "asr.clips[].hypothesis": _HYP, "asr.clips[].status": ("ok", "missing"),
    "asr.clips[].system": asr_eval.KNOWN_SYSTEMS, "asr.clips[].tag": asr_eval.TAGS,
    "asr.tags[].system": asr_eval.KNOWN_SYSTEMS, "asr.tags[].tag": (*asr_eval.TAGS, "ALL"),
    "asr.paired_vs_capcut.missing.ours[]": _ID, "asr.paired_vs_capcut.missing.capcut[]": _ID,
    "asr.paired_vs_capcut.reference": asr_eval.KNOWN_SYSTEMS, "asr.paired_vs_capcut.system": asr_eval.KNOWN_SYSTEMS,
    "kpis[].kpi": KPI_NAMES, "kpis[].status": KPI_STATUSES,
    "latency_cost.runs[].clip_id": _ID, "latency_cost.runs[].cost_scope": _cost_scope_ok,
    "latency_cost.runs[].source": latency_cost.SOURCES,
}
# Dict keys (H-0055 N2): a known field name, or a known system name where the keys are systems.
SYSTEM_KEYED = frozenset({"direction", "asr.paired_vs_capcut.missing", "asr.paired_vs_capcut.word_errors"})
PUBLIC_KEYS = frozenset({
    "experiment", "date", "git_sha", "git_dirty", "testset_hash", "split", "hardware", "latency_valid_for_kpi",
    "asr", "direction", "latency_cost", "kpis",
    "compute_type", "cpu_cores", "cpu_model", "device", "gpu_name", "ram_gb",
    "clips", "tags", "paired_vs_capcut", "cer", "char_errors", "clip_id", "hypothesis", "ref_chars", "ref_words",
    "status", "system", "tag", "wer", "word_errors", "clips_scored", "clips_total", "clips_both_scored", "coverage",
    "missing", "ratio", "reference",
    "lines_correct", "lines_mixed", "lines_total", "lines_unsupported", "pct_correct",
    "kpi", "value",
    "ai_tokens", "cost_usd", "preview_s", "upload_to_export_s", "n", "p50", "p90", "cost_per_success_usd",
    "exports_ok", "exports_total", "success_rate", "runs", "cost_scope", "ok", "source",
})


def _value_ok(rule: Any, v: str) -> bool:
    if isinstance(rule, re.Pattern):
        return bool(rule.match(v))
    if callable(rule):
        return bool(rule(v))
    return v in rule


def _public_violations(o: Any, path: str = "") -> list[str]:
    """Paths holding a string that is off the allowlist or breaks its value rule, or a dict key that is not a known
    field (or system) name."""
    bad: list[str] = []
    if isinstance(o, dict):
        for k, v in o.items():
            known = asr_eval.KNOWN_SYSTEMS if path in SYSTEM_KEYED else PUBLIC_KEYS
            if not isinstance(k, str) or k not in known:
                bad.append(f"{path}.<key {k!r}>")
                continue
            seg = "<system>" if path == "direction" else k
            bad += _public_violations(v, f"{path}.{seg}" if path else seg)
    elif isinstance(o, list):
        for v in o:
            bad += _public_violations(v, f"{path}[]")
    elif isinstance(o, str) and (path not in PUBLIC_STRING_PATHS or not _value_ok(PUBLIC_STRING_PATHS[path], o)):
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
    pub, private = public_result(res)  # refuses before anything is written
    a.out_dir.mkdir(parents=True, exist_ok=True)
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
