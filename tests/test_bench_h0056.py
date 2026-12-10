"""H-0056: Assurance H-0055 findings N1 (held-out custody separation), N2 (allowlist value rules), N3 (dirty tree,
deny by default). Held-out data exists only in custody copies built outside the repo (tests/_bench_custody.py)."""
from __future__ import annotations

import copy
import csv
import json
import re
import shutil
import uuid
from pathlib import Path

import pytest

from bench import asr_eval, latency_cost, run_all, transcribe
from bench.testset.freeze import compute_hash, freeze
from tests._bench_custody import REPO, SMOKE, custody_copy

COMMITTED = REPO / "bench" / "results" / "2026-12-10_smoke.json"
DEV_ONLY_SMOKE_HASH = "6cdd8ee25e40643c1298839482c39df3fb31f623693bfd105db751527c775b7d"


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch):
    for k in ("VAC_HELDOUT_OK", "VAC_TESTSET_DIR", "VAC_DRY_RUN"):
        monkeypatch.delenv(k, raising=False)


@pytest.fixture
def custody(tmp_path: Path) -> Path:
    return custody_copy(tmp_path / "custody")


@pytest.fixture
def in_repo_custody():
    """A held-out-bearing test set placed INSIDE the repo (git-ignored out/), to prove it is refused."""
    d = REPO / "out" / f"pytest-h0056-{uuid.uuid4().hex[:8]}"
    d.parent.mkdir(exist_ok=True)
    try:
        yield custody_copy(d)
    finally:
        shutil.rmtree(d, ignore_errors=True)


def _main(*args: str) -> Path:
    return run_all.main(["--date", "2000-01-01", *args])


# ---- N1(a): held-out only from $VAC_TESTSET_DIR, resolved outside the repo (run_all, transcribe, asr_eval) ----
def test_run_all_heldout_refused_without_testset_env(custody, tmp_path, monkeypatch):
    monkeypatch.setenv("VAC_HELDOUT_OK", "1")
    with pytest.raises(SystemExit, match=r"VAC_TESTSET_DIR.*unset"):
        _main("--experiment", "smoke", "--root", str(custody), "--split", "heldout", "--out-dir", str(tmp_path / "o"))
    assert not (tmp_path / "o").exists()


def test_run_all_heldout_refused_when_testset_is_not_the_env_dir(custody, tmp_path, monkeypatch):
    other = custody_copy(tmp_path / "other")
    monkeypatch.setenv("VAC_HELDOUT_OK", "1")
    monkeypatch.setenv("VAC_TESTSET_DIR", str(other / "testset"))
    with pytest.raises(SystemExit, match="must be \\$VAC_TESTSET_DIR"):
        _main("--experiment", "smoke", "--root", str(custody), "--split", "heldout", "--out-dir", str(tmp_path / "o"))
    assert not (tmp_path / "o").exists()


def test_run_all_heldout_refused_for_in_repo_testset(tmp_path, monkeypatch):
    monkeypatch.setenv("VAC_HELDOUT_OK", "1")
    monkeypatch.setenv("VAC_TESTSET_DIR", str(SMOKE / "testset"))  # env set, but the dir is in the builders' tree
    with pytest.raises(SystemExit, match="inside the repo"):
        _main("--experiment", "smoke", "--split", "heldout", "--out-dir", str(tmp_path / "o"))
    assert not (tmp_path / "o").exists()


def test_run_all_baseline_heldout_in_tree_refused(tmp_path, monkeypatch):
    """Assurance Evidence 5: `--experiment baseline --split heldout` with only VAC_HELDOUT_OK=1 used to run."""
    monkeypatch.setenv("VAC_HELDOUT_OK", "1")
    real_git = run_all._git
    monkeypatch.setattr(run_all, "_git", lambda *a: "" if a[0] == "status" else real_git(*a))
    with pytest.raises(SystemExit, match="VAC_TESTSET_DIR"):
        _main("--experiment", "baseline", "--split", "heldout", "--out-dir", str(tmp_path / "o"))
    assert not (tmp_path / "o").exists()


def test_run_all_heldout_from_out_of_repo_custody_dir_runs(custody, tmp_path, monkeypatch):
    monkeypatch.setenv("VAC_HELDOUT_OK", "1")
    monkeypatch.setenv("VAC_TESTSET_DIR", str(custody / "testset"))
    res = json.loads(_main("--experiment", "smoke", "--root", str(custody), "--split", "heldout",
                           "--out-dir", str(tmp_path / "o")).read_text(encoding="utf-8"))
    assert {r["clip_id"] for r in res["asr"]["clips"]} == {"c04"}
    assert res["testset_hash"] == compute_hash(custody / "testset") != DEV_ONLY_SMOKE_HASH


class _NoModel:
    def __init__(self, *a, **k):
        raise AssertionError("the model must not load before the custody check")


def test_transcribe_heldout_refused_without_testset_env(custody, tmp_path, monkeypatch):
    monkeypatch.setenv("VAC_HELDOUT_OK", "1")
    with pytest.raises(ValueError, match="VAC_TESTSET_DIR"):
        transcribe.run(custody / "testset", tmp_path / "hyp", "ours", split="heldout", device="cpu",
                       compute_type="int8", model_cache=None, model_factory=_NoModel)
    assert not (tmp_path / "hyp").exists()


def test_transcribe_heldout_refused_for_in_repo_testset(tmp_path, monkeypatch):
    monkeypatch.setenv("VAC_HELDOUT_OK", "1")
    monkeypatch.setenv("VAC_TESTSET_DIR", str(SMOKE / "testset"))
    with pytest.raises(ValueError, match="inside the repo"):
        transcribe.run(SMOKE / "testset", tmp_path / "hyp", "ours", split="heldout", device="cpu",
                       compute_type="int8", model_cache=None, model_factory=_NoModel)


def test_transcribe_cli_heldout_refused_without_env_flag(custody, tmp_path, monkeypatch):
    monkeypatch.setenv("VAC_TESTSET_DIR", str(custody / "testset"))
    with pytest.raises(ValueError, match="VAC_HELDOUT_OK"):
        transcribe.main(["--system", "ours", "--split", "heldout", "--hyp-dir", str(tmp_path / "hyp")])


def test_read_labels_heldout_needs_custody_dir(custody, monkeypatch):
    monkeypatch.setenv("VAC_HELDOUT_OK", "1")
    with pytest.raises(ValueError, match="VAC_TESTSET_DIR"):
        asr_eval.read_labels(custody / "testset", "heldout")
    monkeypatch.setenv("VAC_TESTSET_DIR", str(custody / "testset"))
    assert set(asr_eval.read_labels(custody / "testset", "heldout")) == {"c04"}


# ---- N1(b): in-repo test sets are dev-only ----
@pytest.mark.parametrize("ts", [SMOKE / "testset", REPO / "bench" / "testset"])
def test_in_repo_testsets_hold_no_heldout_data(ts):
    rows = list(csv.DictReader((ts / "MANIFEST.csv").read_text(encoding="utf-8").splitlines()))
    assert all(m["split"] == "dev" for m in rows)  # bench/testset is header-only until intake (T-098)
    lab = ts / "LABELS_heldout.csv"
    if lab.is_file():  # bench/testset labels are git-ignored; the smoke one is committed
        assert lab.read_text(encoding="utf-8") == "clip_id,start_s,end_s,text\n"
    asr_eval.require_dev_only(ts)


def test_committed_smoke_is_dev_only_and_its_hash_is_committed():
    assert (SMOKE / "testset" / "FROZEN.sha256").read_text(encoding="utf-8").split()[0] == DEV_ONLY_SMOKE_HASH
    assert compute_hash(SMOKE / "testset") == DEV_ONLY_SMOKE_HASH
    assert not any("c04" in p.name for p in SMOKE.rglob("*"))  # no held-out clip, label or hypothesis anywhere


def test_dev_run_on_the_committed_tree_needs_no_heldout_data(tmp_path):
    res = json.loads(_main("--experiment", "smoke", "--out-dir", str(tmp_path / "o")).read_text(encoding="utf-8"))
    assert res["testset_hash"] == DEV_ONLY_SMOKE_HASH and res["split"] == "dev"


def test_in_repo_testset_with_heldout_data_is_refused(in_repo_custody, tmp_path):
    with pytest.raises(SystemExit, match="must be dev-only"):
        _main("--experiment", "smoke", "--root", str(in_repo_custody), "--out-dir", str(tmp_path / "o"))
    assert not (tmp_path / "o").exists()
    with pytest.raises(ValueError, match="must be dev-only"):
        transcribe.run(in_repo_custody / "testset", tmp_path / "hyp", "ours", split="dev", device="cpu",
                       compute_type="int8", model_cache=None, model_factory=_NoModel)


def test_in_repo_testset_with_only_heldout_labels_is_refused(in_repo_custody, tmp_path):
    ts = in_repo_custody / "testset"
    (ts / "MANIFEST.csv").write_text("".join(ln for ln in (ts / "MANIFEST.csv").read_text(encoding="utf-8")
                                             .splitlines(keepends=True) if ",heldout," not in ln), encoding="utf-8")
    freeze(ts)
    with pytest.raises(ValueError, match="held-out label rows 1"):
        asr_eval.require_dev_only(ts)


# ---- N2: every allowlisted string path has a value rule; keys are known names ----
def test_every_allowlisted_path_has_a_value_rule():
    for path, rule in run_all.PUBLIC_STRING_PATHS.items():
        assert isinstance(rule, (re.Pattern, tuple, frozenset)) or callable(rule), path
        assert rule is not None, path


@pytest.fixture
def base() -> dict:
    return json.loads(COMMITTED.read_text(encoding="utf-8"))


def _sys(r: dict) -> str:
    return next(iter(r["direction"]))


LEAKS = {  # H-0055 Evidence 7 "PASSED (leak)" strings, plus N2 neighbours
    "arabizi identifier key": lambda r: r["asr"].__setitem__("kifak_3amel_eh", 1),
    "arabizi direction system key": lambda r: r["direction"].__setitem__("kifak_3amel_eh", {"pct_correct": 1.0}),
    "latin text in clip_id": lambda r: r["asr"]["clips"][0].__setitem__("clip_id", "kifak 3amel eh"),
    "arabic text in tag": lambda r: r["asr"]["clips"][0].__setitem__("tag", "كيفك اليوم"),
    "arabic text in kpi": lambda r: r["kpis"][0].__setitem__("kpi", "wer_ours[كيفك]"),
    "arabic text in runs source": lambda r: r["latency_cost"]["runs"][0].__setitem__("source", "كيفك حبيبي"),
    "mixed caption in runs source": lambda r: r["latency_cost"]["runs"][0].__setitem__("source", "merci كتير حبيبي"),
    "arabic gpu_name": lambda r: r["hardware"].__setitem__("gpu_name", "كيفك"),
    "arabic cache title as run clip_id": lambda r: r["latency_cost"]["runs"][-1].__setitem__(
        "clip_id", "كيفك حبيبي اليوم-abc123"),
    "text in cost_scope": lambda r: r["latency_cost"]["runs"][-1].__setitem__("cost_scope", "kifak 3amel eh"),
    "unknown stage in cost_scope": lambda r: r["latency_cost"]["runs"][-1].__setitem__(
        "cost_scope", "compute only (kifak); storage and LLM $ excluded"),
    "text in hypothesis path": lambda r: r["asr"]["clips"][0].__setitem__("hypothesis", "hyp/ours/kifak 3amel.json"),
    "unknown system": lambda r: r["asr"]["clips"][0].__setitem__("system", "kifak_3amel_eh"),
    "text in status": lambda r: r["kpis"][0].__setitem__("status", "kifak"),
    "text in missing list": lambda r: r["asr"]["paired_vs_capcut"]["missing"]["ours"].append("كيفك"),
    "arabizi word_errors key": lambda r: r["asr"]["paired_vs_capcut"]["word_errors"].__setitem__("kifak", 1),
    "non-iso date": lambda r: r.__setitem__("date", "kifak"),
    "non-hex git_sha": lambda r: r.__setitem__("git_sha", "kifak 3amel eh"),
    "text in split": lambda r: r.__setitem__("split", "كيفك"),
    "latin key with space": lambda r: r["asr"].__setitem__("kifak 3amel eh", 1),
    "text in direction lines": lambda r: r["direction"][_sys(r)].__setitem__("lines", ["merci كتير"]),
}


@pytest.mark.parametrize("name", sorted(LEAKS))
def test_allowlist_refuses_text_on_allowlisted_paths_and_unknown_keys(base, name):
    res = copy.deepcopy(base)
    LEAKS[name](res)
    with pytest.raises(SystemExit, match="public allowlist"):
        run_all.public_result(res)


def test_committed_smoke_json_passes_the_value_rules(base):
    assert run_all._public_violations(base) == []
    run_all.public_result(base)


def test_from_cache_publishes_hash_suffix_not_title(tmp_path):
    c = tmp_path / "كيفك حبيبي اليوم-abc123"
    c.mkdir()
    shutil.copy(REPO / "tests" / "fixtures" / "bench_timings.json", c / "timings.json")
    r = latency_cost.from_cache(c)
    assert r["clip_id"] == "abc123" and r["source"] == "cache timings.json"
    assert "كيفك" not in json.dumps(r, ensure_ascii=False)


def test_from_cache_without_hash_suffix_is_refused(tmp_path, monkeypatch):
    c = tmp_path / "كيفك حبيبي"
    c.mkdir()
    shutil.copy(REPO / "tests" / "fixtures" / "bench_timings.json", c / "timings.json")
    with pytest.raises(SystemExit, match="video_id suffix"):
        _main("--experiment", "smoke", "--out-dir", str(tmp_path / "o"), "--from-cache", str(c))
    assert not (tmp_path / "o").exists()


def test_end_to_end_arabic_cache_title_never_reaches_public_json(tmp_path):
    c = tmp_path / "caches" / "كيفك حبيبي اليوم-abc123"
    c.mkdir(parents=True)
    shutil.copy(REPO / "tests" / "fixtures" / "bench_timings.json", c / "timings.json")
    pub = _main("--experiment", "smoke", "--out-dir", str(tmp_path / "o"), "--from-cache", str(c)).read_text(
        encoding="utf-8")
    assert "abc123" in pub and not any("؀" <= ch <= "ۿ" for ch in pub)


def test_end_to_end_caption_text_in_runs_source_is_refused(tmp_path):
    root = tmp_path / "smoke"
    shutil.copytree(SMOKE, root)
    runs = root / "runs" / "runs.jsonl"
    runs.write_text(runs.read_text(encoding="utf-8").replace('"synthetic fixture"', '"merci كتير حبيبي"', 1),
                    encoding="utf-8")
    with pytest.raises(SystemExit, match="public allowlist"):
        _main("--experiment", "smoke", "--root", str(root), "--out-dir", str(tmp_path / "o"))
    assert not (tmp_path / "o").exists()


def test_end_to_end_unknown_competitor_dir_is_refused(tmp_path):
    root = tmp_path / "smoke"
    shutil.copytree(SMOKE, root)
    shutil.copytree(root / "competitors" / "capcut", root / "competitors" / "kifak_3amel_eh")
    with pytest.raises(SystemExit, match="public allowlist"):
        _main("--experiment", "smoke", "--root", str(root), "--out-dir", str(tmp_path / "o"))
    assert not (tmp_path / "o").exists()
