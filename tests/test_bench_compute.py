"""H-0051 Addendum A: --device/--compute-type on every bench script, hardware block, env paths, transcribe."""
from __future__ import annotations

import argparse
import json
from types import SimpleNamespace

import pytest

from bench import compute, transcribe


def _parse(argv):
    ap = argparse.ArgumentParser()
    compute.add_compute_args(ap)
    return compute.resolve(ap.parse_args(argv))


def test_compute_type_defaults_per_device():
    assert (_parse([]).device, _parse([]).compute_type) == ("cpu", "int8")
    a = _parse(["--device", "cuda"])
    assert (a.device, a.compute_type) == ("cuda", "float16")
    assert _parse(["--device", "cuda", "--compute-type", "int8_float16"]).compute_type == "int8_float16"


def test_bad_device_rejected():
    with pytest.raises(SystemExit):
        _parse(["--device", "tpu"])


def test_hardware_block_fields(monkeypatch):
    monkeypatch.delenv("VAC_TARGET_SERVER", raising=False)
    h = compute.hardware("cpu", "int8")
    assert set(h) >= {"gpu_name", "cpu_model", "cpu_cores", "ram_gb", "device", "compute_type",
                      "latency_valid_for_kpi"}
    assert h["cpu_cores"] >= 1 and h["ram_gb"] > 0
    assert h["latency_valid_for_kpi"] is False  # only the declared target CPU server counts


def test_latency_valid_only_on_target_cpu_server(monkeypatch):
    monkeypatch.setenv("VAC_TARGET_SERVER", "1")
    assert compute.hardware("cpu", "int8")["latency_valid_for_kpi"] is True
    assert compute.hardware("cuda", "float16")["latency_valid_for_kpi"] is False


def test_env_paths(monkeypatch, tmp_path):
    monkeypatch.setenv("VAC_TESTSET_DIR", str(tmp_path / "ts"))
    monkeypatch.setenv("VAC_MODEL_CACHE", str(tmp_path / "models"))
    assert compute.testset_dir() == tmp_path / "ts"
    assert compute.model_cache() == tmp_path / "models"
    monkeypatch.delenv("VAC_TESTSET_DIR")
    monkeypatch.delenv("VAC_MODEL_CACHE")
    assert compute.testset_dir() == compute.BENCH / "testset"
    assert compute.model_cache() is None  # faster-whisper default cache


@pytest.mark.parametrize("mod", ["asr_eval", "direction_eval", "latency_cost", "run_all", "transcribe",
                                 "testset.freeze"])
def test_every_bench_script_accepts_device_flags(mod):
    import importlib
    m = importlib.import_module(f"bench.{mod}")
    ap = m.build_parser()
    dests = {a.dest for a in ap._actions}
    assert {"device", "compute_type"} <= dests


def test_transcribe_matches_pipeline_decode_and_writes_hyp(tmp_path, monkeypatch):
    from src.ingest.__main__ import build_parser as ingest_parser
    d = ingest_parser().parse_args(["x.mp4"])
    assert transcribe.SYSTEMS["ours"] == d.model and transcribe.BEAM == d.beam

    ts = tmp_path / "testset"
    (ts / "clips").mkdir(parents=True)
    (ts / "MANIFEST.csv").write_text("clip_id,file,tag,split,music,duration_s\nc1,c1.wav,ar_en,heldout,0,1\n"
                                     "c2,c2.wav,ar_en,dev,0,1\n", encoding="utf-8")
    (ts / "clips" / "c1.wav").write_bytes(b"x")
    seen = {}

    class FakeModel:
        def __init__(self, name, device, compute_type, download_root=None):
            seen.update(name=name, device=device, compute_type=compute_type, root=download_root)

        def transcribe(self, audio, **kw):
            seen["kw"] = kw
            w = SimpleNamespace(word=" يلا", start=0.0, end=0.5, probability=0.9)
            seg = SimpleNamespace(id=1, start=0.0, end=0.5, text=" يلا", words=[w])
            return iter([seg]), SimpleNamespace(language="ar", language_probability=0.9, duration=1.0)

    monkeypatch.setattr(transcribe, "load_audio", lambda p: [0.0])
    monkeypatch.setenv("VAC_HELDOUT_OK", "1")  # held-out: env flag + custody dir outside the repo (H-0055 N1(a))
    monkeypatch.setenv("VAC_TESTSET_DIR", str(ts))
    out = transcribe.run(ts, tmp_path / "hyp", "whisper-large-v3", split="heldout", device="cuda",
                         compute_type="float16", model_cache=tmp_path / "m", model_factory=FakeModel)
    assert seen["name"] == "large-v3" and seen["device"] == "cuda" and seen["root"] == str(tmp_path / "m")
    assert seen["kw"]["beam_size"] == transcribe.BEAM and seen["kw"]["word_timestamps"] is True
    assert [p.name for p in out] == ["c1.json"]  # dev clip skipped
    data = json.loads(out[0].read_text(encoding="utf-8"))
    assert data["segments"][0]["text"] == "يلا" and data["device"] == "cuda"
