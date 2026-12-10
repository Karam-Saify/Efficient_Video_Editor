"""Freeze the test set by hash (H-0051, ADR-0030 rule 3): `python -m bench.testset.freeze [--testset DIR] [--check]`.

Hash = sha256 over, in this order:
  for MANIFEST.csv, LABELS_dev.csv, LABELS_heldout.csv (H-0053 F4; both label files must exist, header-only is fine):
  name + b"\\0" + file bytes,
  then for every manifest row sorted by clip_id: clip_id + b"\\0" + sha256(clips/<file> bytes) + b"\\n".
Written to <testset>/FROZEN.sha256. `verify` (called by bench.run_all before anything else) raises FreezeMismatch
when the file is missing or the current hash differs: any edit to a label, the manifest or a clip byte is caught.
Re-freezing is a custody act (assurance-lead), recorded in a commit; never re-freeze to make a run pass.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
from collections.abc import Sequence
from pathlib import Path

FROZEN = "FROZEN.sha256"
HASHED_FILES = ("MANIFEST.csv", "LABELS_dev.csv", "LABELS_heldout.csv")


class FreezeMismatch(RuntimeError):
    pass


def _file_sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def compute_hash(testset: Path) -> str:
    h = hashlib.sha256()
    for name in HASHED_FILES:
        h.update(name.encode() + b"\0" + (testset / name).read_bytes())
    with (testset / "MANIFEST.csv").open(encoding="utf-8", newline="") as f:
        rows = sorted(csv.DictReader(f), key=lambda r: r["clip_id"])
    for r in rows:
        if not r.get("clip_id") or not r.get("file"):
            raise ValueError(f"malformed MANIFEST.csv row: {r}")
        clip = testset / "clips" / r["file"]
        if not clip.is_file():
            raise FileNotFoundError(f"clip file missing for {r['clip_id']}: {clip}")
        h.update(r["clip_id"].encode() + b"\0" + _file_sha(clip).encode() + b"\n")
    return h.hexdigest()


def freeze(testset: Path) -> str:
    digest = compute_hash(testset)
    (testset / FROZEN).write_text(digest + "\n", encoding="utf-8")
    return digest


def verify(testset: Path) -> str:
    f = testset / FROZEN
    if not f.is_file():
        raise FreezeMismatch(f"test set not frozen: {f} missing (run python -m bench.testset.freeze)")
    want = f.read_text(encoding="utf-8").split()[0]
    got = compute_hash(testset)
    if got != want:
        raise FreezeMismatch(f"testset hash mismatch: frozen {want[:12]}..., now {got[:12]}... ({testset})")
    return got


def build_parser() -> argparse.ArgumentParser:
    from bench import compute
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--testset", type=Path, default=None, help="default: $VAC_TESTSET_DIR or bench/testset")
    ap.add_argument("--check", action="store_true", help="verify only, do not write")
    compute.add_compute_args(ap)  # uniform CLI; hashing uses no model
    return ap


def main(argv: Sequence[str] | None = None) -> None:
    from bench import compute
    a = compute.resolve(build_parser().parse_args(argv))
    ts = a.testset or compute.testset_dir()
    print(verify(ts) if a.check else freeze(ts))


if __name__ == "__main__":
    main()
