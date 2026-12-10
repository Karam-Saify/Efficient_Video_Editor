"""H-0051: testset freeze, latency_cost and run_all end to end on the smoke fixture."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from bench import run_all
from bench.latency_cost import from_cache, summarize
from bench.testset.freeze import FreezeMismatch, compute_hash, freeze, verify

SMOKE = Path(__file__).resolve().parents[1] / "bench" / "fixtures" / "smoke"


@pytest.fixture
def ts(tmp_path: Path) -> Path:
    d = tmp_path / "smoke"
    shutil.copytree(SMOKE, d)
    return d


# ---- freeze ----
def test_committed_smoke_freeze_matches():
    assert verify(SMOKE / "testset") == (SMOKE / "testset" / "FROZEN.sha256").read_text().split()[0]


def test_hash_is_deterministic_and_covers_every_input(ts):
    t = ts / "testset"
    h = compute_hash(t)
    assert h == compute_hash(t)
    for rel in ("MANIFEST.csv", "LABELS_dev.csv", "LABELS_heldout.csv", "clips/c03.bin"):
        p = t / rel
        orig = p.read_bytes()
        p.write_bytes(orig + b"\n")  # a trailing newline is still a valid CSV
        assert compute_hash(t) != h, rel
        p.write_bytes(orig)
    assert compute_hash(t) == h


def test_verify_refuses_mismatch_and_missing_freeze(ts):
    t = ts / "testset"
    (t / "clips" / "c01.bin").write_bytes(b"tampered")
    with pytest.raises(FreezeMismatch, match="mismatch"):
        verify(t)
    (t / "FROZEN.sha256").unlink()
    with pytest.raises(FreezeMismatch, match="not frozen"):
        verify(t)
    freeze(t)
    assert verify(t) == compute_hash(t)


def test_missing_clip_file_is_loud(ts):
    (ts / "testset" / "clips" / "c02.bin").unlink()
    with pytest.raises(FileNotFoundError, match="c02.bin"):
        compute_hash(ts / "testset")


# ---- latency_cost ----
def test_summarize_percentiles_and_success_rate():
    recs = [{"clip_id": f"r{i}", "ok": i != 3, "upload_to_export_s": float(i), "preview_s": None,
             "cost_usd": 0.001 * i, "ai_tokens": 100 * i} for i in range(1, 6)]
    s = summarize(recs)
    assert s["success_rate"] == pytest.approx(0.8)
    assert s["exports_total"] == 5
    # successful runs only: [1, 2, 4, 5] -> median 3.0, nearest-rank p90 = 5
    assert s["upload_to_export_s"] == {"n": 4, "p50": 3.0, "p90": 5.0}
    assert s["preview_s"] == {"n": 0, "p50": None, "p90": None}  # not measured, never zero


def test_summarize_empty_is_not_measured():
    s = summarize([])
    assert s["success_rate"] is None and s["upload_to_export_s"]["p50"] is None


def test_from_cache_reads_timings_and_usage(tmp_path):
    c = tmp_path / "كيفك حبيبي-abc123"  # a clip title in the dir name (H-0055 N2)
    c.mkdir()
    stage = {"wall_s": 10.0, "cpu_s": 3600.0, "peak_rss_mb": 1024.0}
    (c / "timings.json").write_text(json.dumps({"schema": "timings/1", "stages": {"ingest": stage, "render": stage}}))
    r = from_cache(c)
    assert r["upload_to_export_s"] == 20.0 and r["ok"] is True and r["ai_tokens"] == 0
    assert r["cost_usd"] > 0 and r["preview_s"] is None
    assert r["clip_id"] == "abc123" and r["source"] == "cache timings.json"  # the title is never published
    (c / "usage.jsonl").write_text(json.dumps({"input_tokens": 5, "output_tokens": 7, "cache_read_input_tokens": 0,
                                               "cache_creation_input_tokens": 0, "ok": True}) + "\n")
    assert from_cache(c)["ai_tokens"] == 12


def test_from_cache_without_render_is_a_failed_export(tmp_path):
    c = tmp_path / "vid-0f0f0f"
    c.mkdir()
    (c / "timings.json").write_text(json.dumps({"stages": {"ingest": {"wall_s": 1, "cpu_s": 1, "peak_rss_mb": 1}}}))
    assert from_cache(c)["ok"] is False


# ---- run_all ----
def test_run_all_smoke_writes_results(ts, tmp_path, capsys):
    out = tmp_path / "results"
    path = run_all.main(["--experiment", "smoke", "--root", str(ts), "--out-dir", str(out), "--date", "2026-12-10"])
    assert path == out / "2026-12-10_smoke.json"
    res = json.loads(path.read_text(encoding="utf-8"))
    assert res["experiment"] == "smoke" and len(res["git_sha"]) == 40
    assert res["testset_hash"] == compute_hash(ts / "testset")
    assert {r["system"] for r in res["asr"]["clips"]} == {"ours", "whisper-large-v3", "capcut"}
    assert res["latency_cost"]["exports_total"] == 3
    kpi = {k["kpi"]: k for k in res["kpis"]}
    assert kpi["fix_time_s"]["value"] is None  # no proxy yet: reported as not measured
    assert "KPI" in capsys.readouterr().out


def test_run_all_is_deterministic_for_same_input(ts, tmp_path):
    a = run_all.main(["--experiment", "smoke", "--root", str(ts), "--out-dir", str(tmp_path / "a"),
                      "--date", "2000-01-01"])
    b = run_all.main(["--experiment", "smoke", "--root", str(ts), "--out-dir", str(tmp_path / "b"),
                      "--date", "2000-01-01"])
    assert a.read_bytes() == b.read_bytes()


def test_run_all_refuses_hash_mismatch(ts, tmp_path):
    (ts / "testset" / "LABELS_dev.csv").write_text("clip_id,start_s,end_s,text\nc01,0,1,changed\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="hash mismatch"):
        run_all.main(["--experiment", "smoke", "--root", str(ts), "--out-dir", str(tmp_path)])
    assert not list(tmp_path.glob("*.json"))


def test_run_all_refuses_empty_labels(ts, tmp_path):
    (ts / "testset" / "LABELS_dev.csv").write_text("clip_id,start_s,end_s,text\n", encoding="utf-8")
    freeze(ts / "testset")  # even a correctly frozen empty label file must not produce a result
    with pytest.raises(SystemExit, match="LABELS_dev.csv is empty"):
        run_all.main(["--experiment", "smoke", "--root", str(ts), "--out-dir", str(tmp_path)])


def test_real_testset_is_empty_until_founder_clips_arrive():
    # T-098: the committed real test set has headers only, so a baseline run must fail loudly today.
    with pytest.raises(SystemExit):
        run_all.main(["--experiment", "baseline", "--out-dir", "/nonexistent-never-written"])


def test_run_all_systems_filter_and_hardware(ts, tmp_path, monkeypatch):
    monkeypatch.delenv("VAC_TARGET_SERVER", raising=False)
    p = run_all.main(["--experiment", "smoke", "--root", str(ts), "--out-dir", str(tmp_path), "--date", "2000-01-01",
                      "--systems", "ours", "capcut", "--device", "cuda"])
    res = json.loads(p.read_text(encoding="utf-8"))
    assert {r["system"] for r in res["asr"]["clips"]} == {"ours", "capcut"}
    assert res["hardware"]["device"] == "cuda" and res["hardware"]["compute_type"] == "float16"
    assert res["latency_valid_for_kpi"] is False
    kpi = {k["kpi"]: k for k in res["kpis"]}
    assert kpi["upload_to_export_s_p90"]["status"].startswith("info")  # never PASS/FAIL off the target server


def test_run_all_baseline_reads_testset_from_env(ts, tmp_path, monkeypatch):
    monkeypatch.setenv("VAC_TESTSET_DIR", str(ts / "testset"))
    real_git = run_all._git
    monkeypatch.setattr(run_all, "_git", lambda *a: "" if a[0] == "status" else real_git(*a))  # clean tree (F5)
    p = run_all.main(["--experiment", "baseline", "--out-dir", str(tmp_path), "--date", "2000-01-01"])
    assert json.loads(p.read_text(encoding="utf-8"))["testset_hash"] == compute_hash(ts / "testset")


# ---- custody (H-0053): committed results hold ids, counts and metrics only ----
def test_run_all_moves_caption_text_to_private(ts, tmp_path):
    out = tmp_path / "results"
    path = run_all.main(["--experiment", "smoke", "--root", str(ts), "--out-dir", str(out), "--date", "2000-01-01"])
    pub = path.read_text(encoding="utf-8")
    assert "incorrect_lines" not in pub
    assert not any("؀" <= c <= "ۿ" for c in pub)  # no Arabic text at all in the public file
    priv = json.loads((out / "private" / "2000-01-01_smoke.json").read_text(encoding="utf-8"))
    assert priv["direction"]["ours"]["incorrect_lines"]  # the text is kept, privately


def test_committed_results_have_no_text():
    for p in sorted((SMOKE.parents[1] / "results").glob("*.json")):
        s = p.read_text(encoding="utf-8")
        assert "incorrect_lines" not in s and not any("\u0600" <= c <= "\u06ff" for c in s), p
        assert run_all._public_violations(json.loads(s)) == [], p  # allowlist, catches Latin/Arabizi text too


def _smoke_result(ts, tmp_path):
    return json.loads(run_all.main(["--experiment", "smoke", "--root", str(ts), "--out-dir", str(tmp_path / "o"),
                                    "--date", "2000-01-01"]).read_text(encoding="utf-8"))


@pytest.mark.parametrize("text", ["kifak 3amel eh", "merci كتير حبيبي", "بدي اعمل download", "hello"])
@pytest.mark.parametrize("where", ["new_field", "numeric_field", "top_level", "kpi_row", "direction"])
def test_public_allowlist_refuses_any_text_outside_it(ts, tmp_path, text, where):
    res = _smoke_result(ts, tmp_path)
    if where == "new_field":
        res["asr"]["clips"][0]["hypothesis_excerpt"] = text
    elif where == "numeric_field":
        res["asr"]["clips"][0]["wer"] = text
    elif where == "top_level":
        res["note"] = text
    elif where == "kpi_row":
        res["kpis"][0]["detail"] = text
    else:
        res["direction"]["ours"]["sample_line"] = text
    with pytest.raises(SystemExit, match="public allowlist"):
        run_all.public_result(res)


@pytest.mark.parametrize("key", ["كيفك", "kifak 3amel", "a" * 65])
def test_public_allowlist_refuses_text_in_dict_keys(ts, tmp_path, key):
    res = _smoke_result(ts, tmp_path)
    res["latency_cost"][key] = 1
    with pytest.raises(SystemExit, match="public allowlist"):
        run_all.public_result(res)


def test_public_allowlist_accepts_the_real_result_and_moves_private_text(ts, tmp_path):
    res = _smoke_result(ts, tmp_path)
    res["direction"]["ours"]["incorrect_lines"] = ["بدي اعمل download"]
    pub, priv = run_all.public_result(res)
    assert "incorrect_lines" not in pub["direction"]["ours"] and priv["direction"]["ours"]["incorrect_lines"]


def test_private_results_and_real_labels_are_git_ignored():
    import subprocess
    repo = SMOKE.parents[2]
    for rel in ("bench/results/private/x.json", "bench/testset/LABELS.csv"):
        r = subprocess.run(["git", "check-ignore", "-q", "--no-index", rel], cwd=repo)
        assert r.returncode == 0, rel


# ---- F5: recorded experiments need a clean tree ----
@pytest.mark.parametrize("exp,needed", [("baseline", True), ("R1-asr-models", True), ("R8", True), ("Rx", True),
                                        ("my-baseline", True), ("Baseline", True), ("r1", True), ("final", True),
                                        ("smoke-x", True), ("Smoke", True), ("dev", True),
                                        ("smoke", False), ("dev-try", False)])
def test_needs_clean_tree(exp, needed):
    assert run_all.needs_clean_tree(exp) is needed


@pytest.mark.parametrize("exp", ["baseline", "R1-asr", "Baseline", "BASELINE", "r1", "r1-asr", "R-1", "base",
                                 "final"])  # H-0055 N3: deny by default
def test_recorded_experiment_refused_on_dirty_tree(ts, tmp_path, monkeypatch, exp):
    monkeypatch.setattr(run_all, "_git", lambda *a: " M bench/run_all.py" if a[0] == "status" else "0" * 40)
    out = tmp_path / "o"
    with pytest.raises(SystemExit, match="clean git tree"):
        run_all.main(["--experiment", exp, "--root", str(ts), "--testset", str(ts / "testset"),
                      "--out-dir", str(out), "--date", "2000-01-01"])
    assert not out.exists()


def test_smoke_still_runs_on_dirty_tree(ts, tmp_path, monkeypatch):
    monkeypatch.setattr(run_all, "_git", lambda *a: " M x" if a[0] == "status" else "0" * 40)
    assert run_all.main(["--experiment", "smoke", "--root", str(ts), "--out-dir", str(tmp_path / "o"),
                         "--date", "2000-01-01"]).exists()
