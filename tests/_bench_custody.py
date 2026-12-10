"""Test helper (H-0056, H-0055 N1): the committed smoke fixture is dev-only; held-out data exists only in a custody
copy built here, outside the repo (tmp_path), from tests/fixtures/bench_heldout."""
from __future__ import annotations

import shutil
from pathlib import Path

from bench.testset.freeze import freeze

REPO = Path(__file__).resolve().parents[1]
SMOKE = REPO / "bench" / "fixtures" / "smoke"
HELDOUT = REPO / "tests" / "fixtures" / "bench_heldout"


def custody_copy(dst: Path) -> Path:
    """Smoke fixture + held-out clip c04 (manifest row, clip, label, ours hypothesis), re-frozen. Returns root."""
    shutil.copytree(SMOKE, dst)
    ts = dst / "testset"
    with (ts / "MANIFEST.csv").open("a", encoding="utf-8") as f:
        f.write((HELDOUT / "MANIFEST_rows.csv").read_text(encoding="utf-8"))
    shutil.copy(HELDOUT / "LABELS_heldout.csv", ts / "LABELS_heldout.csv")
    shutil.copy(HELDOUT / "c04.bin", ts / "clips" / "c04.bin")
    shutil.copy(HELDOUT / "c04.ours.json", dst / "hyp" / "ours" / "c04.json")
    freeze(ts)
    return dst
