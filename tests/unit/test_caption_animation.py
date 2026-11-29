"""H-0049: caption_animation + caption words (schema, validator, ASS, render)."""
from __future__ import annotations

from pathlib import Path

import pytest

from src.common import ROOT, read_json
from src.validate import validate

FIX = ROOT / "tests" / "fixtures" / "timelines" / "animation"
VALID = sorted((FIX / "valid").glob("*.json"))
INVALID = sorted((FIX / "invalid").glob("*.json"))


def test_fixture_counts() -> None:
    assert len(VALID) >= 5 and len(INVALID) >= 5


@pytest.mark.parametrize("path", VALID, ids=lambda p: p.name)
def test_valid_animation_fixture_passes(path: Path) -> None:
    assert validate(read_json(path), base_dir=ROOT) == []


@pytest.mark.parametrize("path", INVALID, ids=lambda p: p.name)
def test_invalid_animation_fixture_is_a_coded_error(path: Path) -> None:
    issues = validate(read_json(path), base_dir=ROOT)
    want = "E_CAPTION_WORDS" if path.stem.startswith(("ai7", "ai8", "ai9")) else "E_SCHEMA"
    assert issues and {i.code for i in issues} == {want}, issues
    assert all(i.path.startswith(("/caption_animation", "/tracks/captions")) for i in issues)
