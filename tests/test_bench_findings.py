"""H-0054: assurance findings H-0053 F2 (paired WER ratio + coverage gate), F3 (label validation),
F4 (dev / held-out label files, held-out access gate)."""
from __future__ import annotations

import json
import math
import shutil
import subprocess
from pathlib import Path

import pytest

from bench import asr_eval, run_all
from bench.testset.freeze import FreezeMismatch, freeze, verify
from tests._bench_custody import custody_copy

SMOKE = Path(__file__).resolve().parents[1] / "bench" / "fixtures" / "smoke"
REPO = SMOKE.parents[2]
HEADER = "clip_id,start_s,end_s,text\n"


@pytest.fixture
def ts(tmp_path: Path) -> Path:
    d = tmp_path / "smoke"
    shutil.copytree(SMOKE, d)
    return d


@pytest.fixture
def custody(tmp_path: Path) -> Path:
    """Held-out custody copy, outside the repo (the committed smoke fixture is dev-only, H-0055 N1(b))."""
    return custody_copy(tmp_path / "custody")


@pytest.fixture(autouse=True)
def _no_heldout_env(monkeypatch):
    monkeypatch.delenv("VAC_HELDOUT_OK", raising=False)
    monkeypatch.delenv("VAC_TESTSET_DIR", raising=False)


def _labels(ts: Path, body: str, split: str = "dev") -> Path:
    (ts / "testset" / f"LABELS_{split}.csv").write_text(HEADER + body, encoding="utf-8")
    freeze(ts / "testset")
    return ts / "testset"


def _run(ts: Path, out: Path, *extra: str) -> dict:
    p = run_all.main(["--experiment", "smoke", "--root", str(ts), "--out-dir", str(out), "--date", "2000-01-01",
                      *extra])
    return json.loads(p.read_text(encoding="utf-8"))


# ---- F3: label validation ----
GOOD = "c01,0.0,1.5,a\nc01,1.5,3.0,b\nc02,0,3,c\nc03,0,3,d\nc05,0,3,e\n"


def test_valid_labels_pass(ts):
    t = _labels(ts, GOOD)
    assert asr_eval.read_labels(t, "dev")["c01"] == "a b"


@pytest.mark.parametrize("row,msg", [
    ("c01,nan,1.0,x", "not finite"),
    ("c01,0.0,inf,x", "not finite"),
    ("c01,abc,1.0,x", "not a number"),
    ("c01,-0.5,1.0,x", "start_s < 0"),
    ("c01,1.0,1.0,x", "start_s >= end_s"),
    ("c01,2.0,1.0,x", "start_s >= end_s"),
    ("c01,0.0,3.6,x", "beyond clip duration"),
    ("c99,0.0,1.0,x", "not in MANIFEST"),
])
def test_invalid_label_rows_are_refused(ts, row, msg):
    t = _labels(ts, row + "\n" + "c02,0,3,c\nc03,0,3,d\nc05,0,3,e\n")
    with pytest.raises(ValueError, match=msg):
        asr_eval.read_labels(t, "dev")


def test_heldout_clip_in_dev_labels_is_refused(custody):
    t = _labels(custody, "c01,0,3,a\nc04,0.0,1.0,x\nc02,0,3,c\nc03,0,3,d\nc05,0,3,e\n")
    with pytest.raises(ValueError, match="split"):
        asr_eval.read_labels(t, "dev")


def test_end_within_half_second_tolerance_is_accepted(ts):
    t = _labels(ts, "c01,0.0,3.5,a\nc02,0,3,c\nc03,0,3,d\nc05,0,3,e\n")
    assert asr_eval.read_labels(t, "dev")["c01"] == "a"


def test_unsorted_rows_are_refused(ts):
    t = _labels(ts, "c01,1.5,3.0,b\nc01,0.0,1.5,a\nc02,0,3,c\nc03,0,3,d\nc05,0,3,e\n")
    with pytest.raises(ValueError, match="not sorted"):
        asr_eval.read_labels(t, "dev")


def test_overlap_beyond_tolerance_is_refused_but_small_overlap_is_ok(ts):
    t = _labels(ts, "c01,0.0,1.6,a\nc01,1.5,3.0,b\nc02,0,3,c\nc03,0,3,d\nc05,0,3,e\n")
    assert asr_eval.read_labels(t, "dev")["c01"] == "a b"  # 0.1 s overlap allowed
    t = _labels(ts, "c01,0.0,1.7,a\nc01,1.5,3.0,b\nc02,0,3,c\nc03,0,3,d\nc05,0,3,e\n")
    with pytest.raises(ValueError, match="overlap"):
        asr_eval.read_labels(t, "dev")


def test_validate_label_rows_reports_every_error():
    errs = asr_eval.validate_label_rows(
        [{"clip_id": "a", "start_s": "nan", "end_s": "1", "text": "x"},
         {"clip_id": "a", "start_s": "-1", "end_s": "9", "text": "y"}],
        {"a": ("dev", 3.0)}, "dev")
    assert len(errs) >= 3 and all(e.startswith("LABELS_dev.csv row") for e in errs)


def test_run_all_refuses_invalid_labels(ts, tmp_path):
    _labels(ts, "c01,nan,1.0,x\nc02,0,3,c\nc03,0,3,d\nc05,0,3,e\n")  # re-frozen: the hash check passes
    with pytest.raises(SystemExit, match="run_all refused: .*not finite"):
        _run(ts, tmp_path / "o")
    assert not (tmp_path / "o").exists()


# ---- F4: separate label files, held-out access gate ----
def test_default_split_is_dev(ts, tmp_path):
    res = _run(ts, tmp_path)
    assert res["split"] == "dev"
    assert {r["clip_id"] for r in res["asr"]["clips"]} == {"c01", "c02", "c03", "c05"}


def test_heldout_requires_env(ts, tmp_path, monkeypatch):
    with pytest.raises(SystemExit, match="VAC_HELDOUT_OK"):
        _run(ts, tmp_path / "o", "--split", "heldout")
    assert not (tmp_path / "o").exists()
    with pytest.raises(ValueError, match="VAC_HELDOUT_OK"):
        asr_eval.read_labels(ts / "testset", "heldout")


def test_heldout_with_env_prints_access_log_line(custody, tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("VAC_HELDOUT_OK", "1")
    monkeypatch.setenv("VAC_TESTSET_DIR", str(custody / "testset"))
    res = _run(custody, tmp_path / "o", "--split", "heldout")
    assert {r["clip_id"] for r in res["asr"]["clips"]} == {"c04"}
    out = capsys.readouterr().out
    line = next(ln for ln in out.splitlines() if ln.startswith("| 2000-01-01 | smoke |"))
    assert res["git_sha"] in line and res["testset_hash"] in line and "2000-01-01_smoke.json" in line
    assert line.count("|") == 6  # Date | Gate | Purpose | Commands | By
    assert "data/heldout/ACCESS_LOG.md" in out


def test_dev_run_prints_no_access_log_line(ts, tmp_path, capsys):
    _run(ts, tmp_path)
    assert "ACCESS_LOG" not in capsys.readouterr().out


def test_legacy_single_label_file_is_refused(ts):
    (ts / "testset" / "LABELS.csv").write_text(HEADER, encoding="utf-8")
    with pytest.raises(ValueError, match="legacy LABELS.csv"):
        asr_eval.read_labels(ts / "testset", "dev")


def test_missing_split_label_file_is_loud(ts):
    (ts / "testset" / "LABELS_heldout.csv").unlink()
    with pytest.raises(FileNotFoundError):
        freeze(ts / "testset")


def test_freeze_covers_both_label_files(ts):
    t = ts / "testset"
    verify(t)
    for name in ("LABELS_dev.csv", "LABELS_heldout.csv"):
        orig = (t / name).read_bytes()
        (t / name).write_bytes(orig + b"c04,0,1,x\n")
        with pytest.raises(FreezeMismatch):
            verify(t)
        (t / name).write_bytes(orig)
        verify(t)


def test_real_split_label_files_are_git_ignored():
    for rel in ("bench/testset/LABELS_dev.csv", "bench/testset/LABELS_heldout.csv", "bench/testset/LABELS.csv"):
        assert subprocess.run(["git", "check-ignore", "-q", "--no-index", rel], cwd=REPO).returncode == 0, rel


# ---- F2: paired WER ratio vs the reference competitor, coverage gate ----
def _ours_c05(ts: Path, text: str) -> None:
    (ts / "hyp" / "ours" / "c05.json").write_text(json.dumps(
        {"model": "fixture", "segments": [{"id": 1, "start": 0.0, "end": 3.0, "text": text}]}), encoding="utf-8")


def test_ratio_counts_missing_hypothesis_as_wer_one_and_fails_on_coverage(ts, tmp_path, capsys):
    res = _run(ts, tmp_path)
    p = res["asr"]["paired_vs_capcut"]
    assert p["clips_total"] == 4 and p["clips_both_scored"] == 3 and p["coverage"] == 0.75
    assert p["missing"] == {"capcut": [], "ours": ["c05"]}
    clips = {(r["system"], r["clip_id"]): r for r in res["asr"]["clips"]}
    errs = {s: sum(clips[(s, c)].get("word_errors", clips[(s, c)]["ref_words"]) for c in ("c01", "c02", "c03", "c05"))
            for s in ("ours", "capcut")}
    assert p["ratio"] == pytest.approx(errs["ours"] / errs["capcut"])
    kpi = {k["kpi"]: k for k in res["kpis"]}
    assert kpi["wer_ratio_vs_capcut"]["value"] == p["ratio"]
    assert kpi["wer_ratio_vs_capcut"]["status"] == "FAIL"  # coverage < 100 %, whatever the value
    assert kpi["wer_ratio_coverage"]["value"] == 0.75 and kpi["wer_ratio_coverage"]["status"] == "FAIL"
    assert "wer_ratio_coverage" in capsys.readouterr().out


def test_removing_an_ours_hypothesis_cannot_improve_the_ratio(ts, tmp_path):
    _ours_c05(ts, "kifak 3amel eh")
    full = _run(ts, tmp_path / "full")
    (ts / "hyp" / "ours" / "c05.json").unlink()
    part = _run(ts, tmp_path / "part")
    assert full["asr"]["paired_vs_capcut"]["coverage"] == 1.0
    assert part["asr"]["paired_vs_capcut"]["ratio"] > full["asr"]["paired_vs_capcut"]["ratio"]
    k_full = {k["kpi"]: k for k in full["kpis"]}["wer_ratio_vs_capcut"]
    k_part = {k["kpi"]: k for k in part["kpis"]}["wer_ratio_vs_capcut"]
    assert k_full["status"] in ("PASS", "FAIL") and k_part["status"] == "FAIL"


def test_full_coverage_ratio_is_judged_on_target(ts, tmp_path):
    _ours_c05(ts, "kifak 3amel eh")
    res = _run(ts, tmp_path)
    k = {k["kpi"]: k for k in res["kpis"]}
    exp = "PASS" if res["asr"]["paired_vs_capcut"]["ratio"] <= 0.5 else "FAIL"
    assert k["wer_ratio_vs_capcut"]["status"] == exp and k["wer_ratio_coverage"]["status"] == "PASS"


def test_paired_ratio_unit():
    clips = [
        {"system": "ours", "clip_id": "a", "status": "ok", "word_errors": 1, "ref_words": 10},
        {"system": "ours", "clip_id": "b", "status": "missing", "ref_words": 5},
        {"system": "capcut", "clip_id": "a", "status": "ok", "word_errors": 4, "ref_words": 10},
        {"system": "capcut", "clip_id": "b", "status": "ok", "word_errors": 1, "ref_words": 5},
        {"system": "other", "clip_id": "c", "status": "ok", "word_errors": 0, "ref_words": 3},
    ]
    p = asr_eval.paired_ratio(clips, "ours", "capcut")
    assert p["ratio"] == pytest.approx((1 + 5) / (4 + 1)) and p["coverage"] == 0.5 and p["clips_total"] == 2


def test_paired_ratio_without_reference_system_is_not_measured():
    p = asr_eval.paired_ratio([{"system": "ours", "clip_id": "a", "status": "ok", "word_errors": 0,
                                "ref_words": 3}], "ours", "capcut")
    assert p["ratio"] is None and p["clips_total"] == 0
    assert not math.isnan(p["coverage"] or 0.0)


def test_systems_filter_without_capcut_is_not_measured(ts, tmp_path):
    res = _run(ts, tmp_path, "--systems", "ours")
    k = {k["kpi"]: k for k in res["kpis"]}
    assert k["wer_ratio_vs_capcut"]["status"] == "not measured"
