"""H-0052: the Kaggle notebook parses, pins the repo, carries no secrets or clip paths, and dry-runs on CPU."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
NB = REPO / "bench" / "kaggle" / "run_bench.ipynb"


@pytest.fixture(scope="module")
def nb() -> dict:
    return json.loads(NB.read_text(encoding="utf-8"))


def _src(cell: dict) -> str:
    return "".join(cell["source"])


def _code(nb: dict) -> list[str]:
    return [_src(c) for c in nb["cells"] if c["cell_type"] == "code"]


def test_notebook_is_nbformat4(nb):
    assert nb["nbformat"] == 4 and nb["nbformat_minor"] >= 4
    assert nb["metadata"]["kernelspec"]["language"] == "python"
    for c in nb["cells"]:
        assert c["cell_type"] in ("code", "markdown") and isinstance(c["source"], list)
        assert isinstance(c["metadata"], dict) and "id" in c
        if c["cell_type"] == "code":
            assert c["outputs"] == [] and c["execution_count"] is None  # committed without outputs
    for i, src in enumerate(_code(nb)):
        compile(src, f"cell{i}", "exec")  # plain Python, no IPython magics


def test_config_cell_pins_repo_and_experiment(nb):
    cfg = _code(nb)[0]
    assert re.search(r'^REPO_SHA = "[0-9a-f]{40}"', cfg, re.M)
    assert re.search(r'^EXPERIMENT = "R[123]"', cfg, re.M)
    for name in ("SYSTEMS", "DEVICE = \"cuda\"", "COMPUTE_TYPE = \"float16\"", "VAC_TESTSET_DIR", "VAC_MODEL_CACHE",
                 "DRY_RUN"):
        assert name in cfg, name


def test_repo_sha_exists_in_this_repo(nb):
    sha = re.search(r'^REPO_SHA = "([0-9a-f]{40})"', _code(nb)[0], re.M).group(1)
    assert subprocess.run(["git", "cat-file", "-e", f"{sha}^{{commit}}"], cwd=REPO).returncode == 0


def test_no_secrets_or_clip_paths(nb):
    text = NB.read_text(encoding="utf-8")
    for pat in (r"(?i)api[_-]?key", r"(?i)secret", r"(?i)password", r"\bhf_[A-Za-z0-9]{10,}", r"(?i)kaggle\.json",
                r"(?i)bearer", r"ghp_", r"\.mp4|\.mov|\.m4a|\.wav", r"samples/", r"bench/testset/clips", r"cache/"):
        assert not re.search(pat, text), pat
    assert not any("؀" <= ch <= "ۿ" for ch in text)  # no Arabic (no label or caption text)
    assert "/kaggle/input/vac-testset" in text  # clips come only from the private dataset path


def test_requirements_kaggle_are_pinned():
    txt = (REPO / "bench/kaggle/requirements-kaggle.txt").read_text(encoding="utf-8")
    lines = [ln.split("#")[0].strip() for ln in txt.splitlines()]
    reqs = [ln for ln in lines if ln]
    assert reqs and all(re.fullmatch(r"[A-Za-z0-9_.\-]+==[0-9][^\s]*", r) for r in reqs), reqs
    lock = (REPO / "requirements.txt").read_text()
    for r in reqs:  # same versions as the runtime lock
        assert r in lock, r


def test_dry_run_on_cpu_writes_results_with_hardware_and_sha(nb, tmp_path):
    script = "\n\n".join(_code(nb))
    env = {**os.environ, "VAC_DRY_RUN": "1", "VAC_REPO_DIR": str(REPO), "VAC_WORK_DIR": str(tmp_path)}
    env.pop("VAC_TESTSET_DIR", None)
    env.pop("VAC_HELDOUT_OK", None)
    r = subprocess.run([sys.executable, "-c", script], cwd=tmp_path, env=env, capture_output=True, text=True,
                       timeout=300)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    res_files = sorted((tmp_path / "results").glob("*_smoke.json"))
    assert len(res_files) == 1
    res = json.loads(res_files[0].read_text(encoding="utf-8"))
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    assert res["git_sha"] == head and res["hardware"]["device"] == "cpu"
    side = json.loads(res_files[0].with_suffix(".notebook.json").read_text(encoding="utf-8"))
    assert side["dry_run"] is True and side["repo_sha"] and side["results_git_sha"] == head
    assert side["hardware"]["cpu_cores"] >= 1 and side["testset_hash"] == res["testset_hash"]
    assert "wer_ratio_vs_capcut" in r.stdout  # KPI table printed


def test_hash_mismatch_refuses(nb, tmp_path):
    import shutil
    ts = tmp_path / "ts"
    shutil.copytree(REPO / "bench/fixtures/smoke/testset", ts)
    (ts / "LABELS_dev.csv").write_text((ts / "LABELS_dev.csv").read_text(encoding="utf-8") + "c01,2.9,3.0,x\n",
                                       encoding="utf-8")
    script = "\n\n".join(_code(nb))
    env = {**os.environ, "VAC_DRY_RUN": "1", "VAC_REPO_DIR": str(REPO), "VAC_WORK_DIR": str(tmp_path),
           "VAC_DRY_RUN_TESTSET": str(ts)}
    r = subprocess.run([sys.executable, "-c", script], cwd=tmp_path, env=env, capture_output=True, text=True,
                       timeout=300)
    assert r.returncode != 0 and "REFUSED" in r.stdout + r.stderr
    assert not (tmp_path / "results").exists()


def test_expected_hash_defaults_to_committed_dev_only_hash(nb, tmp_path):
    """H-0055 N1(c) / OQ2: a correctly frozen dataset that holds held-out data is refused (dev-only hash differs)."""
    from tests._bench_custody import custody_copy
    cfg = _code(nb)[0]
    assert 'EXPECTED_TESTSET_HASH = ""' in cfg and "DEV-ONLY" in cfg
    assert "bench/testset" in "\n".join(_code(nb))
    ts = custody_copy(tmp_path / "custody") / "testset"  # frozen OK, but not the dev-only test set
    script = "\n\n".join(_code(nb))
    env = {**os.environ, "VAC_DRY_RUN": "1", "VAC_REPO_DIR": str(REPO), "VAC_WORK_DIR": str(tmp_path),
           "VAC_DRY_RUN_TESTSET": str(ts)}
    env.pop("VAC_TESTSET_DIR", None)
    r = subprocess.run([sys.executable, "-c", script], cwd=tmp_path, env=env, capture_output=True, text=True,
                       timeout=300)
    assert r.returncode != 0 and "is not the logged" in r.stdout + r.stderr
    assert not (tmp_path / "results").exists()
