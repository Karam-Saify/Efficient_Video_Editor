"""S-20: `tracks.overlays[]` schema (additive) + validator rules. Fixtures are inline (the brief's OWNED PATHS
allow tests/test_overlay*.py only): 6 valid, 7 invalid, each invalid one with the exact code it must raise."""
from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import pytest

from src.common import SCHEMA_PATH, read_json
from src.validate import validate

ROOT = Path(__file__).resolve().parents[1]


def base(**overlay: Any) -> dict[str, Any]:
    tl: dict[str, Any] = {
        "version": "0.1", "canvas": {"width": 1080, "height": 1920, "fps": 30}, "target_duration_ms": 6000,
        "sources": [{"id": "srcA", "path": "tests/fixtures/media/src_a.txt", "duration_ms": 10000}],
        "tracks": {"video": [{"id": "c1", "source": "srcA", "in_ms": 2000, "out_ms": 8000}]},
    }
    if overlay:
        tl["tracks"]["overlays"] = [{"id": "o1", "text": "السعر الحقيقي", "start_ms": 0, "end_ms": 2000,
                                     "position": "top", **overlay}]
    return tl


def with_overlays(items: list[dict[str, Any]]) -> dict[str, Any]:
    tl = base()
    tl["tracks"]["overlays"] = items
    return tl


def ov(i: int, text: str, a: int, b: int, pos: str = "top", **kw: Any) -> dict[str, Any]:
    return {"id": f"o{i}", "text": text, "start_ms": a, "end_ms": b, "position": pos, **kw}


VALID = {
    "v1_arabic_top": base(),
    "v2_latin_center_label": base(text="Link in bio", position="center", style="label"),
    "v3_mixed_two_lines_badge": base(text="خصم 50%\nToday only", position="lower_third", style="badge"),
    "v4_every_position": with_overlays([ov(i, "عنوان", i * 1000, i * 1000 + 1000, p) for i, p in
                                        enumerate(["top", "upper_third", "center", "lower_third", "bottom"])]),
    "v5_overlapping_windows_to_the_end": with_overlays([ov(1, "أ", 0, 6000), ov(2, "B", 3000, 6000, "bottom")]),
    "v6_empty_track": with_overlays([]),
}
INVALID = {  # name -> (timeline, expected code)
    "i1_missing_position": (with_overlays([{"id": "o1", "text": "x", "start_ms": 0, "end_ms": 100}]), "E_SCHEMA"),
    "i2_unknown_position": (base(position="left"), "E_SCHEMA"),
    "i3_unknown_style": (base(style="neon"), "E_SCHEMA"),
    "i4_ass_tag_injection": (base(text="{\\b1}hi"), "E_SCHEMA"),
    "i5_float_ms": (base(start_ms=0.0), "E_SCHEMA"),
    "i6_end_after_timeline": (base(end_ms=6001), "E_OVERLAY_BOUNDS"),
    "i7_empty_window": (base(start_ms=1000, end_ms=1000), "E_OVERLAY_BOUNDS"),
    "i8_duplicate_id": (with_overlays([ov(1, "a", 0, 100), ov(1, "b", 100, 200)]), "E_DUPLICATE_ID"),
    "i9_extra_field": (base(dir="rtl"), "E_SCHEMA"),
}


def test_overlay_schema_is_optional_and_additive() -> None:
    tracks = read_json(SCHEMA_PATH)["properties"]["tracks"]
    assert "overlays" in tracks["properties"] and "overlays" not in tracks["required"]
    assert validate(base(), ROOT) == []  # a timeline without overlays is unaffected


@pytest.mark.parametrize("name", sorted(VALID))
def test_valid_overlay_fixtures(name: str) -> None:
    assert validate(copy.deepcopy(VALID[name]), ROOT) == []


@pytest.mark.parametrize("name", sorted(INVALID))
def test_invalid_overlay_fixtures(name: str) -> None:
    tl, code = INVALID[name]
    issues = validate(copy.deepcopy(tl), ROOT)
    assert issues and {i.code for i in issues} == {code}, issues
    assert all(i.path.startswith("/tracks/overlays") for i in issues), issues


def test_fixture_counts_meet_the_schema_first_rule() -> None:
    assert len(VALID) >= 5 and len(INVALID) >= 5
