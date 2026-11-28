"""S-20: add_text_overlay / remove_text_overlay (src/edit/ops_overlay.py): pure, validated, history/undo-compatible,
and kept in place by the cutting ops of src/edit/ops.py (overlays are output time, like zooms)."""
from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import pytest

from src.captions import captions_from_words
from src.edit import ops, ops_overlay
from src.edit.history import History
from src.edit.ops import EditContext, OpError
from src.edit.ops_overlay import add_text_overlay, remove_text_overlay

ROOT = Path(__file__).resolve().parents[1]
WORDS = [("w0000", 0, "Hello", 1000, 1400), ("w0001", 0, "um", 1500, 1700), ("w0002", 0, "world", 1800, 2300),
         ("w0003", 1, "مرحبا", 6000, 6600), ("w0004", 1, "بكم", 6700, 7200)]
CTX = EditContext(words=tuple({"id": i, "source": "srcA", "seg": s, "text": t, "start_ms": a, "end_ms": b}
                              for i, s, t, a, b in WORDS), source_id="srcA", base_dir=ROOT)


def base() -> dict[str, Any]:
    clips = [{"id": "c1", "source": "srcA", "in_ms": 0, "out_ms": 10000}]
    return {"version": "0.1", "canvas": {"width": 1080, "height": 1920, "fps": 30}, "target_duration_ms": 10000,
            "sources": [{"id": "srcA", "path": "tests/fixtures/media/src_a.txt", "duration_ms": 10000}],
            "tracks": {"video": clips, "captions": captions_from_words(list(CTX.words), clips, "srcA")}}


def test_add_is_pure_validated_and_numbers_ids() -> None:
    tl0 = base()
    before = copy.deepcopy(tl0)
    tl1 = add_text_overlay(tl0, CTX, "السعر الحقيقي", 0, 2000, "top")
    assert tl0 == before
    tl2 = add_text_overlay(tl1, CTX, "Link in bio", 500, 1500, "bottom", style="badge")
    assert tl2["tracks"]["overlays"] == [
        {"id": "o1", "text": "السعر الحقيقي", "start_ms": 0, "end_ms": 2000, "position": "top", "style": "title"},
        {"id": "o2", "text": "Link in bio", "start_ms": 500, "end_ms": 1500, "position": "bottom", "style": "badge"},
    ]
    assert tl2["tracks"]["video"] == tl0["tracks"]["video"] and tl2["tracks"]["captions"] == tl0["tracks"]["captions"]


def test_ids_never_reuse_a_removed_one_and_order_is_by_time() -> None:
    tl = add_text_overlay(base(), CTX, "B", 3000, 4000, "center")
    tl = add_text_overlay(tl, CTX, "A", 1000, 2000, "center")
    assert [o["id"] for o in tl["tracks"]["overlays"]] == ["o2", "o1"]  # sorted by start_ms
    tl = remove_text_overlay(tl, CTX, "o2")
    tl = add_text_overlay(tl, CTX, "C", 5000, 6000, "center")
    assert [o["id"] for o in tl["tracks"]["overlays"]] == ["o1", "o3"]


def test_remove_last_overlay_drops_the_track() -> None:
    tl = remove_text_overlay(add_text_overlay(base(), CTX, "x", 0, 100, "top"), CTX, "o1")
    assert "overlays" not in tl["tracks"] and tl == base()
    with pytest.raises(OpError, match="E_OP_OVERLAY"):
        remove_text_overlay(tl, CTX, "o1")


@pytest.mark.parametrize("a, b", [(-1, 100), (0, 10001), (500, 500), (600, 500), (0, 33)])
def test_range_errors(a: int, b: int) -> None:
    with pytest.raises(OpError, match="E_OP_RANGE"):
        add_text_overlay(base(), CTX, "x", a, b, "top")


@pytest.mark.parametrize("text", ["", "   ", "{\\b1}x", "a}b", "back\\slash", "tab\there", "שלום", "x" * 121])
def test_text_errors(text: str) -> None:
    with pytest.raises(OpError, match="E_OP_TEXT"):
        add_text_overlay(base(), CTX, text, 0, 1000, "top")


def test_unknown_position_or_style() -> None:
    with pytest.raises(OpError, match="E_OP_PRESET"):
        add_text_overlay(base(), CTX, "x", 0, 1000, "left")
    with pytest.raises(OpError, match="E_OP_PRESET"):
        add_text_overlay(base(), CTX, "x", 0, 1000, "top", style="neon")


def test_ops_table_registers_both_and_is_merged_with_core_ops() -> None:
    assert ops_overlay.OVERLAY_OPS == {"add_text_overlay": add_text_overlay, "remove_text_overlay": remove_text_overlay}
    assert set(ops_overlay.OVERLAY_OPS).isdisjoint(ops.OPS)


def test_history_roundtrip_and_undo_are_byte_identical(tmp_path: Path) -> None:
    h = History(tmp_path / "history")
    v0 = base()
    h.save(v0)
    h.save(add_text_overlay(h.head()[1], CTX, "خصم 50%\nToday only", 0, 3000, "lower_third", style="label"))
    assert h.head()[1]["tracks"]["overlays"][0]["text"] == "خصم 50%\nToday only"
    assert h.undo() == v0
    h2 = History(tmp_path / "again")
    h2.save(v0)
    h2.save(add_text_overlay(v0, CTX, "خصم 50%\nToday only", 0, 3000, "lower_third", style="label"))
    h.save(add_text_overlay(v0, CTX, "خصم 50%\nToday only", 0, 3000, "lower_third", style="label"))
    assert (tmp_path / "history" / "v1.json").read_bytes() == (tmp_path / "again" / "v1.json").read_bytes()
    json.loads((tmp_path / "again" / "v1.json").read_text(encoding="utf-8"))


def test_delete_words_shifts_later_overlays_by_the_removed_length() -> None:
    tl = add_text_overlay(base(), CTX, "after", 7000, 9000, "top")
    tl = add_text_overlay(tl, CTX, "spans", 1000, 3000, "center")
    cut = ops.delete_words(tl, CTX, ["w0001"])  # removes [1500, 1700) snapped outward to the 30 fps grid
    removed = 10000 - ops.total_ms(cut)
    got = {o["text"]: (o["start_ms"], o["end_ms"]) for o in cut["tracks"]["overlays"]}
    assert got == {"spans": (1000, 3000 - removed), "after": (7000 - removed, 9000 - removed)}


def test_cut_that_removes_a_whole_overlay_is_refused() -> None:
    tl = add_text_overlay(base(), CTX, "um", 1500, 1700, "top")
    with pytest.raises(OpError, match="E_OP_OVERLAY"):
        ops.delete_words(tl, CTX, ["w0001"])
    with pytest.raises(OpError, match="E_OP_OVERLAY"):
        ops.trim(add_text_overlay(base(), CTX, "late", 7000, 9000, "top"), CTX, 0, 2000)


def test_trim_keeps_and_rebases_an_overlay_inside_the_window() -> None:
    tl = ops.trim(add_text_overlay(base(), CTX, "in", 3000, 4000, "top"), CTX, 2000, 6000)
    assert [(o["start_ms"], o["end_ms"]) for o in tl["tracks"]["overlays"]] == [(1000, 2000)]
