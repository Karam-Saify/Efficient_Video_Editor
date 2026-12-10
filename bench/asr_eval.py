"""ASR accuracy: WER + CER per clip and per tag, after `bench.normalize_ar` (H-0051, ADR-0030 R1).

Reference: `LABELS.csv` rows of a clip, sorted by start_s, texts joined with a space.
Systems and where their hypotheses come from (one file per clip_id):
- `ours`:              <hyp_dir>/ours/<clip_id>.json             (src.ingest transcript JSON; `bench.transcribe`)
- `whisper-large-v3`:  <hyp_dir>/whisper-large-v3/<clip_id>.json (plain large-v3, same JSON)
- each competitor:     <competitors_dir>/<tool>/<clip_id>.srt     (exported by hand by the Founder)
A `.srt` or `.txt` file is accepted for any system as well.

Definitions (computed by code, I-4):
- WER = word-level Levenshtein distance (sub + del + ins) / reference word count.
- CER = character-level Levenshtein distance over the normalised strings, single spaces counted as characters
  (jiwer-compatible) / reference character count.
- Per tag (and "ALL"): corpus-level, sum of errors / sum of reference lengths over the clips that HAVE a
  hypothesis; `clips_scored` / `clips_total` shows coverage. A missing hypothesis is a row with status "missing",
  never a silent zero or a silent skip.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from bench.normalize_ar import normalize

TAGS = ("lebanese_ar", "ar_en", "ar_fr", "arabizi")
SPLITS = ("dev", "heldout")
BASE_SYSTEMS = ("ours", "whisper-large-v3")
MANIFEST_FIELDS = ("clip_id", "file", "tag", "split", "music", "duration_s")
LABEL_FIELDS = ("clip_id", "start_s", "end_s", "text")
_TIME = re.compile(r"^\s*\d+:\d+:\d+[,.]\d+\s*-->")
_TAG = re.compile(r"<[^>]*>|\{[^}]*\}")


# ---- distances ----
def edit_distance(ref: Sequence[Any], hyp: Sequence[Any]) -> int:
    prev = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        cur = [i] + [0] * len(hyp)
        for j, h in enumerate(hyp, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (r != h))
        prev = cur
    return prev[-1]


def wer(ref: str, hyp: str) -> tuple[int, int]:
    """(word errors, reference words) after normalisation."""
    r, h = normalize(ref).split(), normalize(hyp).split()
    if not r:
        raise ValueError("empty reference")
    return edit_distance(r, h), len(r)


def cer(ref: str, hyp: str) -> tuple[int, int]:
    """(character errors, reference characters) after normalisation; spaces count."""
    r, h = normalize(ref), normalize(hyp)
    if not r:
        raise ValueError("empty reference")
    return edit_distance(r, h), len(r)


# ---- inputs ----
def _read_csv(path: Path, fields: Sequence[str]) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as f:
        rd = csv.DictReader(f)
        if tuple(rd.fieldnames or ()) != tuple(fields):
            raise ValueError(f"{path}: header must be {','.join(fields)}, got {rd.fieldnames}")
        return list(rd)


def read_manifest(testset: Path) -> list[dict[str, Any]]:
    rows = _read_csv(testset / "MANIFEST.csv", MANIFEST_FIELDS)
    if not rows:
        raise ValueError(f"{testset / 'MANIFEST.csv'} is empty")
    seen: set[str] = set()
    out = []
    for r in rows:
        if r["clip_id"] in seen:
            raise ValueError(f"duplicate clip_id {r['clip_id']}")
        seen.add(r["clip_id"])
        if r["tag"] not in TAGS:
            raise ValueError(f"{r['clip_id']}: tag {r['tag']!r} not in {TAGS}")
        if r["split"] not in SPLITS:
            raise ValueError(f"{r['clip_id']}: split {r['split']!r} not in {SPLITS}")
        if r["music"] not in ("0", "1"):
            raise ValueError(f"{r['clip_id']}: music must be 0 or 1")
        out.append({**r, "music": int(r["music"]), "duration_s": float(r["duration_s"])})
    return out


def read_labels(testset: Path) -> dict[str, str]:
    rows = _read_csv(testset / "LABELS.csv", LABEL_FIELDS)
    if not rows:
        raise ValueError(f"{testset / 'LABELS.csv'} is empty: no reference transcripts, nothing to score")
    by: dict[str, list[tuple[float, str]]] = {}
    for r in rows:
        s, e = float(r["start_s"]), float(r["end_s"])
        if e < s:
            raise ValueError(f"{r['clip_id']}: end_s < start_s")
        by.setdefault(r["clip_id"], []).append((s, r["text"].strip()))
    return {cid: " ".join(t for _, t in sorted(v)) for cid, v in by.items()}


def parse_srt(text: str) -> list[str]:
    """Cue texts (one string per cue, inner lines joined by a space), tags and indices dropped."""
    cues, cur = [], []
    for ln in text.replace("﻿", "").splitlines() + [""]:
        s = ln.strip()
        if not s:
            if cur:
                cues.append(" ".join(cur))
            cur = []
        elif _TIME.match(s) or (s.isdigit() and not cur):
            continue
        else:
            cur.append(_TAG.sub("", s).strip())
    return [" ".join(c.split()) for c in cues if c.strip()]


def transcript_text(t: dict[str, Any]) -> str:
    return " ".join(" ".join(seg["text"].split()) for seg in t["segments"] if seg["text"].strip())


def hypothesis_lines(path: Path) -> list[str]:
    """Hypothesis as caption-ish lines: SRT cues, transcript segments, or txt lines."""
    raw = path.read_text(encoding="utf-8")
    if path.suffix == ".srt":
        return parse_srt(raw)
    if path.suffix == ".json":
        return [" ".join(s["text"].split()) for s in json.loads(raw)["segments"] if s["text"].strip()]
    return [ln.strip() for ln in raw.splitlines() if ln.strip()]


def system_dirs(hyp_dir: Path, competitors_dir: Path) -> dict[str, Path]:
    d = {s: hyp_dir / s for s in BASE_SYSTEMS}
    if competitors_dir.is_dir():
        d.update({p.name: p for p in sorted(competitors_dir.iterdir()) if p.is_dir()})
    return d


def find_hypothesis(sys_dir: Path, clip_id: str) -> Path | None:
    for ext in (".json", ".srt", ".txt"):
        p = sys_dir / f"{clip_id}{ext}"
        if p.is_file():
            return p
    return None


# ---- evaluation ----
def _agg(rows: list[dict[str, Any]], total: int) -> dict[str, Any]:
    ok = [r for r in rows if r["status"] == "ok"]
    we, wn = sum(r["word_errors"] for r in ok), sum(r["ref_words"] for r in ok)
    ce, cn = sum(r["char_errors"] for r in ok), sum(r["ref_chars"] for r in ok)
    return {"clips_scored": len(ok), "clips_total": total,
            "wer": we / wn if wn else None, "cer": ce / cn if cn else None}


def evaluate(testset: Path, hyp_dir: Path, competitors_dir: Path, *, split: str = "heldout",
             systems: Sequence[str] | None = None) -> dict[str, Any]:
    """`systems`: restrict to these names (a name with no hypothesis directory scores as all-missing)."""
    manifest = [m for m in read_manifest(testset) if m["split"] == split]
    labels = read_labels(testset)
    if not manifest:
        raise ValueError(f"no clips with split={split}")
    unlabeled = [m["clip_id"] for m in manifest if m["clip_id"] not in labels]
    if unlabeled:
        raise ValueError(f"clips without labels in LABELS.csv: {unlabeled}")
    clips: list[dict[str, Any]] = []
    found = system_dirs(hyp_dir, competitors_dir)
    chosen = found if systems is None else {s: found.get(s, hyp_dir / s) for s in systems}
    for system, sdir in chosen.items():
        for m in manifest:
            row: dict[str, Any] = {"system": system, "clip_id": m["clip_id"], "tag": m["tag"]}
            hp = find_hypothesis(sdir, m["clip_id"])
            if hp is None:
                clips.append({**row, "status": "missing"})
                continue
            hyp = " ".join(hypothesis_lines(hp))
            we, wn = wer(labels[m["clip_id"]], hyp)
            ce, cn = cer(labels[m["clip_id"]], hyp)
            clips.append({**row, "status": "ok", "hypothesis": str(hp), "word_errors": we, "ref_words": wn,
                          "char_errors": ce, "ref_chars": cn, "wer": we / wn, "cer": ce / cn})
    tags = []
    for system in dict.fromkeys(r["system"] for r in clips):
        srows = [r for r in clips if r["system"] == system]
        for tag in (*TAGS, "ALL"):
            trows = srows if tag == "ALL" else [r for r in srows if r["tag"] == tag]
            if trows:
                tags.append({"system": system, "tag": tag, **_agg(trows, len(trows))})
    return {"split": split, "clips": clips, "tags": tags}


def build_parser() -> argparse.ArgumentParser:
    from bench import compute
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--testset", type=Path, default=None, help="default: $VAC_TESTSET_DIR or bench/testset")
    ap.add_argument("--hyp-dir", type=Path, default=Path("bench/hyp"))
    ap.add_argument("--competitors-dir", type=Path, default=Path("bench/competitors"))
    ap.add_argument("--split", choices=SPLITS, default="heldout")
    ap.add_argument("--systems", nargs="*", default=None, help="default: all found")
    compute.add_compute_args(ap)  # recorded only: scoring runs no model
    return ap


def main(argv: Sequence[str] | None = None) -> None:
    from bench import compute
    a = compute.resolve(build_parser().parse_args(argv))
    res = evaluate(a.testset or compute.testset_dir(), a.hyp_dir, a.competitors_dir, split=a.split, systems=a.systems)
    print(json.dumps(res["tags"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
