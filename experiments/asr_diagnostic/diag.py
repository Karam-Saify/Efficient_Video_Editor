"""EXP-012 ASR diagnostic harness (DRAFT prereg: company/experiments/EXP-012-asr-diagnostic.md).

Arms per clip (all on the same 16 kHz mono audio, same model, beam 1, seed-free/deterministic decode):
  detect   : language detection on N evenly spaced 30 s windows (default 5), per-window top-1 + prob
  auto_vad / auto_novad : transcribe with language=None, vad_filter on / off
  ar_vad / ar_novad     : transcribe forced language='ar', vad_filter on / off
  demucs_ar             : pluggable vocals-separation hook; skips with NOT_INSTALLED if demucs is absent

Refuses to run on quarantine/ unless LABELS.csv has speech+languages filled for every clip (ADR-0022)
and --confirm-labels is passed. Self-test (no quarantine): --selftest.

  .venv/bin/python experiments/asr_diagnostic/diag.py --selftest
  .venv/bin/python experiments/asr_diagnostic/diag.py --dev --model large-v3-turbo --confirm-labels
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SR = 16000
WIN_S = 30
ARABIC = re.compile(r"[؀-ۿݐ-ݿ]")
ARMS = [("auto_vad", None, True), ("auto_novad", None, False), ("ar_vad", "ar", True), ("ar_novad", "ar", False)]


def load_audio(path: Path):
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32)


def windows(n_samples: int, k: int) -> list[tuple[int, int]]:
    """k evenly spaced WIN_S windows; shorter clips yield fewer (never overlapping, never empty)."""
    w = WIN_S * SR
    if n_samples <= w:
        return [(0, n_samples)] if n_samples else []
    k = max(1, min(k, n_samples // w))
    if k == 1:
        return [((n_samples - w) // 2, (n_samples - w) // 2 + w)]
    step = (n_samples - w) / (k - 1)
    return [(int(i * step), int(i * step) + w) for i in range(k)]


def demucs_vocals(audio_path: Path, out_dir: Path) -> tuple[Path | None, str]:
    """Pluggable hook. Demucs is NOT a project dependency (new dep = T2). Returns (vocals_wav, note)."""
    if importlib.util.find_spec("demucs") is None:
        return None, "NOT_INSTALLED"
    r = subprocess.run([sys.executable, "-m", "demucs", "--two-stems", "vocals", "-o", str(out_dir), str(audio_path)],
                       capture_output=True, text=True)
    hits = list(out_dir.rglob("vocals.wav"))
    return (hits[0], "OK") if r.returncode == 0 and hits else (None, f"FAILED rc={r.returncode}")


def transcribe_arm(model, audio, lang, vad) -> dict[str, Any]:
    segs, info = model.transcribe(audio, language=lang, beam_size=1, vad_filter=vad, word_timestamps=False,
                                  condition_on_previous_text=False, temperature=0.0)
    text = " ".join(s.text.strip() for s in segs).strip()
    words = text.split()
    ar_chars = len(ARABIC.findall(text))
    letters = len(re.findall(r"\w", text)) or 1
    dur = len(audio) / SR
    return {"language": info.language, "language_prob": round(info.language_probability, 3), "words": len(words),
            "words_per_min": round(len(words) / dur * 60, 1) if dur else 0.0,
            "arabic_char_frac": round(ar_chars / letters, 3), "text": text}


def diagnose(clip: Path, model, k: int, demucs_dir: Path) -> dict[str, Any]:
    audio = load_audio(clip)
    det = []
    for a, b in windows(len(audio), k):
        lang, prob, _ = model.detect_language(audio[a:b])
        det.append({"start_s": round(a / SR, 1), "lang": lang, "prob": round(float(prob), 3)})
    res: dict[str, Any] = {"clip": clip.name, "duration_s": round(len(audio) / SR, 1), "detect": det, "arms": {}}
    for name, lang, vad in ARMS:
        res["arms"][name] = transcribe_arm(model, audio, lang, vad)
    wav = demucs_dir / "in.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-ac", "2", "-ar", "44100", str(wav)], check=True)
    voc, note = demucs_vocals(wav, demucs_dir)
    if voc is None:
        res["arms"]["demucs_ar"] = {"status": note}
    else:
        vaudio = load_audio(voc)
        res["arms"]["demucs_ar"] = {"status": note, **transcribe_arm(model, vaudio, "ar", True)}
    return res


def read_labels(path: Path) -> dict[str, dict[str, str]]:
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    bad = [r["file"] for r in rows if not (r.get("speech") or "").strip() or not (r.get("languages") or "").strip()]
    if bad:
        raise SystemExit(f"WAITING_FOR_LABELS: LABELS.csv incomplete for {len(bad)} clip(s) (ADR-0022). Not running.")
    return {r["file"]: r for r in rows}


def summarise(results: list[dict], labels: dict[str, dict[str, str]]) -> list[dict]:
    """Per-clip pass flags vs Founder labels. Primary: Arabic-labelled speech clips."""
    out = []
    for r in results:
        lab = labels.get(r["clip"], {})
        is_ar = "ar" in (lab.get("languages", "").lower())
        speech = (lab.get("speech", "").strip().lower() in {"yes", "y", "true", "1", "speech"})
        votes = [d["lang"] for d in r["detect"]]
        row = {"clip": r["clip"], "label_speech": speech, "label_ar": is_ar,
               "detect_majority": max(set(votes), key=votes.count) if votes else None,
               "detect_ar_frac": round(votes.count("ar") / len(votes), 2) if votes else None}
        for n, a in r["arms"].items():
            row[f"{n}_wpm"] = a.get("words_per_min")
            row[f"{n}_arfrac"] = a.get("arabic_char_frac")
        out.append(row)
    return out


def selftest() -> int:
    """No quarantine, no labels: synthetic tone+noise clip, tiny model if cached. Checks plumbing only."""
    assert windows(0, 5) == [] and windows(10 * SR, 5) == [(0, 10 * SR)]
    w = windows(200 * SR, 5)
    assert len(w) == 5 and w[0][0] == 0 and w[-1][1] == 200 * SR and all(b - a == WIN_S * SR for a, b in w)
    assert len(windows(61 * SR, 5)) == 2
    note = demucs_vocals(Path("x"), Path("."))[1]
    print(f"[selftest] windows ok; demucs hook -> {note}")
    if shutil.which("ffmpeg") is None:
        print("[selftest] ffmpeg missing: plumbing check skipped")
        return 1
    from faster_whisper import WhisperModel
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        clip = td / "synth.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=220:d=12", "-f", "lavfi",
                        "-i", "anoisesrc=d=12:a=0.05", "-filter_complex", "amix=inputs=2", str(clip)], check=True)
        model = WhisperModel("tiny", device="cpu", compute_type="int8", local_files_only=True)
        res = diagnose(clip, model, 3, td)
    assert set(res["arms"]) == {n for n, _, _ in ARMS} | {"demucs_ar"} and len(res["detect"]) == 1
    row = summarise([res], {"synth.wav": {"speech": "no", "languages": "none"}})[0]
    assert row["label_speech"] is False
    print(f"[selftest] PASS arms={list(res['arms'])} demucs={res['arms']['demucs_ar']['status']}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--dev", action="store_true", help="run on quarantine/dev (needs filled LABELS.csv)")
    ap.add_argument("--confirm-labels", action="store_true", help="Founder labels verified (ADR-0022)")
    ap.add_argument("--model", default="large-v3-turbo")
    ap.add_argument("--windows", type=int, default=5)
    ap.add_argument("--out", default=str(ROOT / "company/experiments/explore/exp012"))
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.dev:
        ap.error("pass --selftest or --dev")
    dev = ROOT / "quarantine/dev"
    labels = read_labels(dev / "LABELS.csv")
    if not a.confirm_labels:
        raise SystemExit("Refusing: pass --confirm-labels once the Founder has spot-checked LABELS.csv.")
    from faster_whisper import WhisperModel
    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    results = []
    for clip in sorted(dev.glob("*.mp4")):
        with tempfile.TemporaryDirectory() as td:
            results.append(diagnose(clip, model, a.windows, Path(td)))
        print("done", clip.name, flush=True)
    (out / "results.json").write_text(json.dumps({"model": a.model, "results": results}, ensure_ascii=False, indent=1))
    summ = summarise(results, labels)
    with (out / "summary.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summ[0]))
        w.writeheader()
        w.writerows(summ)
    print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
