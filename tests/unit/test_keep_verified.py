"""H-0058 / STATE R3: cuts keep `human_verified` captions (re-timed by code) and report the ones a cut removed."""
from __future__ import annotations

import copy
from typing import Any

from src.edit import ops
from tests.unit.test_edit_ops import CTX, base


def verified(tl: dict[str, Any], idx: int, text: str) -> dict[str, Any]:
    out = copy.deepcopy(tl)
    out["tracks"]["captions"][idx].update(text=text, human_verified=True)
    return out


def caps(tl: dict[str, Any]) -> list[dict[str, Any]]:
    return tl["tracks"]["captions"]


def test_verified_caption_after_the_cut_is_kept_and_shifted() -> None:
    plain = ops.delete_words(base(), CTX, ["w0001"])  # "um" 1500-1700
    tl0 = verified(base(), 2, "مرحبا بكم يا جماعة")
    tl = ops.delete_words(tl0, CTX, ["w0001"])
    kept = [c for c in caps(tl) if c.get("human_verified")]
    assert len(kept) == 1 and kept[0]["text"] == "مرحبا بكم يا جماعة" and kept[0]["id"] == caps(tl0)[2]["id"]
    machine = next(c for c in caps(plain) if c["text"] == "مرحبا بكم")
    assert (kept[0]["start_ms"], kept[0]["end_ms"]) == (machine["start_ms"], machine["end_ms"])  # same shift
    assert not any(c["text"] == "مرحبا بكم" for c in caps(tl))  # no machine duplicate under it
    assert ops.lost_verified(tl0, tl) == []


def test_verified_caption_before_the_cut_keeps_its_times() -> None:
    tl0 = verified(base(), 0, "Hello, world")
    tl = ops.delete_words(tl0, CTX, ["w0005"])  # "editing", after caption 0
    c0 = caps(tl)[0]
    assert c0["human_verified"] and c0["text"] == "Hello, world"
    assert (c0["start_ms"], c0["end_ms"]) == (caps(tl0)[0]["start_ms"], caps(tl0)[0]["end_ms"])


def test_cut_inside_a_verified_caption_removes_it_and_reports_it() -> None:
    tl0 = verified(base(), 0, "Hello world")
    tl = ops.delete_words(tl0, CTX, ["w0001"])  # "um" is inside caption 0
    assert not any(c.get("human_verified") for c in caps(tl))
    assert " ".join(c["text"] for c in caps(tl)).startswith("Hello world")  # machine captions rebuilt from words
    assert ops.lost_verified(tl0, tl) == [{"id": caps(tl0)[0]["id"], "text": "Hello world"}]


def test_ids_stay_unique_and_captions_sorted() -> None:
    tl = ops.delete_words(verified(base(), 1, "this is EDITING"), CTX, ["w0001"])
    ids = [c["id"] for c in caps(tl)]
    starts = [c["start_ms"] for c in caps(tl)]
    assert len(ids) == len(set(ids)) and starts == sorted(starts)


def test_trim_and_set_duration_keep_verified_captions_too() -> None:
    tl0 = verified(base(), 1, "this is editing!")
    for tl in (ops.trim(tl0, CTX, 1000, 5000), ops.set_duration(tl0, CTX, 7000)):
        assert [c["text"] for c in caps(tl) if c.get("human_verified")] == ["this is editing!"]
        assert ops.lost_verified(tl0, tl) == []


def test_text_change_counts_as_lost() -> None:
    tl0 = verified(base(), 0, "Hello world")
    tl1 = copy.deepcopy(tl0)
    caps(tl1)[0]["text"] = "Hello"
    assert ops.lost_verified(tl0, tl1) == [{"id": caps(tl0)[0]["id"], "text": "Hello world"}]
