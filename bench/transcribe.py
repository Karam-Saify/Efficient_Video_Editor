"""Produce ASR hypotheses for the bench: <hyp_dir>/<system>/<clip_id>.json (H-0051 + Addendum A).

    python -m bench.transcribe --system ours|whisper-large-v3 [--split dev|heldout] [--device cuda]

Systems: `ours` = the pipeline's ASR (src.ingest defaults: large-v3-turbo, auto language, beam 5, word timestamps,
VAD); `whisper-large-v3` = plain large-v3 with the same decode settings. Same JSON as src.ingest's transcript, plus
`device` and `compute_type`. Audio comes from src.ingest.load_audio (read-only import). On cpu/int8 this is the
pipeline's own call; on cuda only device/compute_type differ (model comparison, not a latency KPI).
Clips: $VAC_TESTSET_DIR (default bench/testset). `--split heldout` needs VAC_HELDOUT_OK=1 and the test set from
$VAC_TESTSET_DIR resolved outside the repo (H-0055 N1(a)); an in-repo test set must be dev-only (N1(b)).
Model weights: $VAC_MODEL_CACHE (default faster-whisper's cache).
Running it downloads the model if absent: large-v3 is ~3 GB (out of scope for H-0051 in the Codespace).
"""
from __future__ import annotations

import argparse
import json
import time
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from bench import compute
from bench.asr_eval import SPLITS, read_manifest, require_dev_only, require_split_access
from src.ingest.__main__ import load_audio

SYSTEMS = {"ours": "large-v3-turbo", "whisper-large-v3": "large-v3"}
BEAM = 5


def _model_factory() -> Callable[..., Any]:
    from faster_whisper import WhisperModel
    return WhisperModel


def run(testset: Path, hyp_dir: Path, system: str, *, split: str, device: str, compute_type: str,
        model_cache: Path | None, model_factory: Callable[..., Any] | None = None) -> list[Path]:
    name = SYSTEMS[system]
    require_split_access(split, testset)  # before the model loads or any clip is read
    require_dev_only(testset)
    factory = model_factory or _model_factory()
    model = factory(name, device=device, compute_type=compute_type,
                    download_root=str(model_cache) if model_cache else None)
    written = []
    for m in read_manifest(testset):
        if m["split"] != split:
            continue
        t0 = time.time()
        segments, info = model.transcribe(load_audio(testset / "clips" / m["file"]), language=None,
                                          beam_size=BEAM, word_timestamps=True, vad_filter=True)
        segs = [{"id": s.id, "start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip(),
                 "words": [{"w": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3),
                            "p": round(w.probability, 3)} for w in (s.words or [])]} for s in segments]
        data = {"model": name, "system": system, "device": device, "compute_type": compute_type,
                "language_requested": "auto", "language": info.language,
                "language_probability": round(info.language_probability, 3),
                "audio_duration": round(info.duration, 3), "runtime_sec": round(time.time() - t0, 1),
                "segments": segs}
        out = hyp_dir / system / f"{m['clip_id']}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        written.append(out)
    return written


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--system", choices=tuple(SYSTEMS), required=True)
    ap.add_argument("--testset", type=Path, default=None, help="default: $VAC_TESTSET_DIR or bench/testset")
    ap.add_argument("--hyp-dir", type=Path, default=compute.BENCH / "hyp")
    ap.add_argument("--split", choices=SPLITS, default="dev")  # H-0054: dev by default, like run_all
    compute.add_compute_args(ap)
    return ap


def main(argv: Sequence[str] | None = None) -> None:
    a = compute.resolve(build_parser().parse_args(argv))
    for p in run(a.testset or compute.testset_dir(), a.hyp_dir, a.system, split=a.split, device=a.device,
                 compute_type=a.compute_type, model_cache=compute.model_cache()):
        print(p)


if __name__ == "__main__":
    main()
