"""ASR accuracy: WER + CER per clip and per tag, after `bench.normalize_ar` (H-0051, ADR-0030 R1).

Reference: the rows of a clip in `LABELS_<split>.csv` (`LABELS_dev.csv`, `LABELS_heldout.csv`; H-0053 F4), in file
order (which must be sorted by start_s), texts joined with a space. Rows are validated (F3, `validate_label_rows`):
finite numbers, 0 <= start_s < end_s <= duration_s + 0.5, sorted, overlaps <= 0.1 s, clip in MANIFEST with that split.
Reading held-out labels needs env `VAC_HELDOUT_OK=1` AND a test set read from `$VAC_TESTSET_DIR` that resolves
outside the repo (ADR-0030 Addendum 1, H-0055 N1(a): Assurance-only custody dir, logged). A test set inside the repo
must be dev-only: no held-out manifest rows and a header-only `LABELS_heldout.csv` (H-0055 N1(b), `require_dev_only`).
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
- `paired_ratio` (H-0053 F2): WER ratio ours / reference competitor over the clips evaluated for BOTH systems, a
  missing hypothesis counted as WER 1.0 (errors = reference words) for the system that lacks it; with coverage =
  clips where both have a hypothesis / clips paired. The KPI is FAIL whenever coverage < 100 %.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from bench.normalize_ar import normalize

TAGS = ("lebanese_ar", "ar_en", "ar_fr", "arabizi")
SPLITS = ("dev", "heldout")
BASE_SYSTEMS = ("ours", "whisper-large-v3")
COMPETITORS = ("capcut",)  # H-0055 N2: a new competitor dir name is added here on purpose (reviewed), never free text
KNOWN_SYSTEMS = BASE_SYSTEMS + COMPETITORS
MANIFEST_FIELDS = ("clip_id", "file", "tag", "split", "music", "duration_s")
LABEL_FIELDS = ("clip_id", "start_s", "end_s", "text")
LABEL_FILES = {sp: f"LABELS_{sp}.csv" for sp in SPLITS}
LABELS_FILES_HELDOUT = LABEL_FILES["heldout"]
END_TOLERANCE_S = 0.5   # end_s may exceed the manifest duration by this much (rounding of hand labels)
OVERLAP_TOLERANCE_S = 0.1
HELDOUT_ENV = "VAC_HELDOUT_OK"
TESTSET_ENV = "VAC_TESTSET_DIR"
REPO = Path(__file__).resolve().parents[1]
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


def heldout_allowed() -> bool:
    return os.environ.get(HELDOUT_ENV) == "1"


def _inside_repo(p: Path) -> bool:
    return p.resolve().is_relative_to(REPO)


def require_split_access(split: str, testset: Path | None = None) -> None:
    """Held-out (H-0055 N1(a)): env flag AND the test set is $VAC_TESTSET_DIR, resolved outside the repo."""
    if split not in SPLITS:
        raise ValueError(f"split {split!r} not in {SPLITS}")
    if split != "heldout":
        return
    if not heldout_allowed():
        raise ValueError(f"held-out labels are Assurance-only (ADR-0030 Addendum 1): set {HELDOUT_ENV}=1 and log "
                         "the run in data/heldout/ACCESS_LOG.md")
    env = os.environ.get(TESTSET_ENV)
    if not env:
        raise ValueError(f"held-out runs read the custody test set only from ${TESTSET_ENV} (H-0055 N1(a)); "
                         "it is unset")
    if testset is None or Path(testset).resolve() != Path(env).resolve():
        raise ValueError(f"held-out test set must be ${TESTSET_ENV} ({env}), not {testset} (H-0055 N1(a))")
    if _inside_repo(Path(env)):
        raise ValueError(f"held-out test set ${TESTSET_ENV}={env} resolves inside the repo; the custody dir must be "
                         "outside it (H-0055 N1(a), I-6)")


def require_dev_only(testset: Path) -> None:
    """A test set inside the repo (builders' tree) holds no held-out rows, clips or labels (H-0055 N1(b))."""
    if not _inside_repo(testset):
        return
    with (testset / "MANIFEST.csv").open(encoding="utf-8", newline="") as f:
        held = [r.get("clip_id") for r in csv.DictReader(f) if (r.get("split") or "").strip() != "dev"]
    lab = testset / LABELS_FILES_HELDOUT
    rows = [ln for ln in lab.read_text(encoding="utf-8").splitlines()[1:] if ln.strip()] if lab.is_file() else []
    if held or rows:
        raise ValueError(f"in-repo test set {testset} must be dev-only (H-0055 N1(b)): held-out manifest rows "
                         f"{held}, held-out label rows {len(rows)}; held-out data lives in the custody dir only")


def _num(v: str) -> float | None:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def validate_label_rows(rows: Sequence[dict[str, str]], clips: dict[str, tuple[str, float]],
                        split: str) -> list[str]:
    """Every problem in a label file (empty list = valid). `clips`: clip_id -> (split, duration_s) from MANIFEST."""
    errs: list[str] = []
    last: dict[str, tuple[float, float]] = {}
    for i, r in enumerate(rows, 2):  # row 1 is the header
        at = f"{LABEL_FILES[split]} row {i} ({r.get('clip_id')})"
        cid = r.get("clip_id", "")
        if cid not in clips:
            errs.append(f"{at}: clip not in MANIFEST.csv")
        elif clips[cid][0] != split:
            errs.append(f"{at}: clip has split {clips[cid][0]!r} in MANIFEST.csv, not {split!r}")
        s, e = _num(r.get("start_s", "")), _num(r.get("end_s", ""))
        if s is None or e is None:
            errs.append(f"{at}: start_s/end_s not a number")
            continue
        if not (math.isfinite(s) and math.isfinite(e)):
            errs.append(f"{at}: start_s/end_s not finite")
            continue
        if s < 0:
            errs.append(f"{at}: start_s < 0")
        if s >= e:
            errs.append(f"{at}: start_s >= end_s")
        if cid in clips and e > clips[cid][1] + END_TOLERANCE_S:
            errs.append(f"{at}: end_s {e} beyond clip duration {clips[cid][1]} + {END_TOLERANCE_S}")
        if cid in last:
            ps, pe = last[cid]
            if s < ps:
                errs.append(f"{at}: rows not sorted by start_s within the clip")
            elif s < pe - OVERLAP_TOLERANCE_S:
                errs.append(f"{at}: overlaps the previous row by {pe - s:.3f} s (> {OVERLAP_TOLERANCE_S} s)")
        last[cid] = (s, e)
    return errs


def read_labels(testset: Path, split: str = "dev") -> dict[str, str]:
    """Validated reference text per clip of `split`. Refuses the legacy single LABELS.csv (dev+held-out mixed)."""
    require_split_access(split, testset)
    if (testset / "LABELS.csv").exists():
        raise ValueError(f"{testset / 'LABELS.csv'}: legacy LABELS.csv mixes dev and held-out; split it into "
                         f"{' and '.join(LABEL_FILES.values())} (H-0053 F4)")
    path = testset / LABEL_FILES[split]
    rows = _read_csv(path, LABEL_FIELDS)
    if not rows:
        raise ValueError(f"{path} is empty: no reference transcripts, nothing to score")
    clips = {m["clip_id"]: (m["split"], m["duration_s"]) for m in read_manifest(testset)}
    errs = validate_label_rows(rows, clips, split)
    if errs:
        raise ValueError(f"{len(errs)} invalid label row(s): " + "; ".join(errs[:10]))
    by: dict[str, list[str]] = {}
    for r in rows:
        by.setdefault(r["clip_id"], []).append(r["text"].strip())
    return {cid: " ".join(v) for cid, v in by.items()}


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


def paired_ratio(clips: Sequence[dict[str, Any]], system: str, reference: str) -> dict[str, Any]:
    """H-0053 F2. WER(system)/WER(reference) over the clips both were evaluated on; missing hypothesis = WER 1.0."""
    rows = {(r["system"], r["clip_id"]): r for r in clips}
    paired = sorted({c for s, c in rows if s == system} & {c for s, c in rows if s == reference})
    err = {system: 0, reference: 0}
    missing: dict[str, list[str]] = {system: [], reference: []}
    both = 0
    for c in paired:
        ok = True
        for s in (system, reference):
            r = rows[(s, c)]
            if r["status"] == "ok":
                err[s] += r["word_errors"]
            else:
                err[s] += r["ref_words"]
                missing[s].append(c)
                ok = False
        both += ok
    total = len(paired)
    return {"system": system, "reference": reference, "clips_total": total, "clips_both_scored": both,
            "coverage": both / total if total else None, "missing": missing,
            "word_errors": err, "ratio": err[system] / err[reference] if total and err[reference] else None}


def evaluate(testset: Path, hyp_dir: Path, competitors_dir: Path, *, split: str = "dev",
             systems: Sequence[str] | None = None) -> dict[str, Any]:
    """`systems`: restrict to these names (a name with no hypothesis directory scores as all-missing)."""
    manifest = [m for m in read_manifest(testset) if m["split"] == split]
    labels = read_labels(testset, split)
    if not manifest:
        raise ValueError(f"no clips with split={split}")
    unlabeled = [m["clip_id"] for m in manifest if m["clip_id"] not in labels]
    if unlabeled:
        raise ValueError(f"clips without labels in {LABEL_FILES[split]}: {unlabeled}")
    clips: list[dict[str, Any]] = []
    found = system_dirs(hyp_dir, competitors_dir)
    chosen = found if systems is None else {s: found.get(s, hyp_dir / s) for s in systems}
    for system, sdir in chosen.items():
        for m in manifest:
            row: dict[str, Any] = {"system": system, "clip_id": m["clip_id"], "tag": m["tag"]}
            hp = find_hypothesis(sdir, m["clip_id"])
            if hp is None:  # ref_words/ref_chars kept so a missing clip can be scored as WER 1.0 (paired_ratio)
                clips.append({**row, "status": "missing", "ref_words": len(normalize(labels[m["clip_id"]]).split()),
                              "ref_chars": len(normalize(labels[m["clip_id"]]))})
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
    ap.add_argument("--split", choices=SPLITS, default="dev", help=f"heldout needs {HELDOUT_ENV}=1")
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
