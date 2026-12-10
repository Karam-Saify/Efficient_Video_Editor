"""H-0058 / ADR-0027 item 6: caption base direction = majority script, forced with U+200E (LRM) / U+200F (RLM).

`dir` is computed by code (src/bidi.majority_dir, H-0024 G3 strong-character count). The renderer prefixes every
caption line whose first strong character disagrees with `dir` with the matching mark, so libass's auto base
direction (ASS Encoding -1, FriBidi P2/P3) lands on `dir`. The oracle is libfribidi itself (ctypes).
"""
from __future__ import annotations

import ctypes
import ctypes.util

import pytest

from src.bidi import LRM, RLM, majority_dir
from src.captions import captions_from_words
from src.render.fontrun import FONT_L, TAG, classify, tag_lines

CASES = [
    ("هيدا c'est parfait", "ltr"),  # Lebanese + French: mostly Latin letters, first strong is Arabic
    ("this is تمام يا زلمة", "rtl"),  # English + Arabic: mostly Arabic letters, first strong is Latin
    ("kifak 3am bt3mel shi", "ltr"),  # Arabizi: Latin letters and digits only
    ("مرحبا بكم في القناة", "rtl"),
    ("Link in bio", "ltr"),
    ("iPhone جديد جدا جدا", "rtl"),  # was laid out LTR under the first-strong rule (E6)
]


@pytest.mark.parametrize("text, expected", CASES)
def test_majority_dir(text: str, expected: str) -> None:
    assert majority_dir(text) == expected


def test_no_strong_character_is_ltr() -> None:
    assert majority_dir("250 2026 !?") == "ltr"


def test_marks_do_not_count_towards_majority() -> None:
    assert majority_dir(RLM + "ok") == "ltr" and majority_dir(LRM + "تمام") == "rtl"


def _fribidi_par_dir():
    name = ctypes.util.find_library("fribidi")
    if not name:
        pytest.skip("libfribidi not installed")
    lib = ctypes.CDLL(name)
    lib.fribidi_get_bidi_type.restype = ctypes.c_uint32
    lib.fribidi_get_par_direction.restype = ctypes.c_uint32
    ltr = 0x00000110  # FRIBIDI_PAR_LTR

    def par_dir(s: str) -> str | None:
        n = len(s)
        types = (ctypes.c_uint32 * n)(*[lib.fribidi_get_bidi_type(ord(c)) for c in s])
        d = lib.fribidi_get_par_direction(types, n)
        return None if d not in (ltr, 0x00000111) else ("ltr" if d == ltr else "rtl")
    return par_dir


@pytest.mark.parametrize("text, expected", CASES)
def test_rendered_line_base_direction_is_majority_per_fribidi(text: str, expected: str) -> None:
    """What libass will lay out: FriBidi paragraph direction of the ASS text with tags removed."""
    import re
    par_dir = _fribidi_par_dir()
    ass = tag_lines(text, expected)
    plain = re.sub(r"\{[^}]*\}", "", ass)
    assert par_dir(plain) == expected


def test_mark_only_when_first_strong_disagrees() -> None:
    assert tag_lines("مرحبا", "rtl") == "مرحبا"  # unchanged: byte-identical to the pre-H-0058 output
    assert tag_lines("Link in bio", "ltr") == TAG["L"] + "Link in bio"
    assert tag_lines("هيدا c'est parfait", "ltr").startswith(LRM)
    assert tag_lines("this is تمام", "rtl").startswith(RLM)
    assert tag_lines("مرحبا") == "مرحبا"  # no dir given: no mark (old callers)


def test_every_line_of_a_two_line_caption_gets_its_mark() -> None:
    out = tag_lines("this is\nتمام يا زلمة", "rtl")
    first, second = out.split("\\N")
    assert first.startswith(RLM) and not second.startswith(RLM)


def test_marks_are_not_refused_and_do_not_change_font_runs() -> None:
    assert classify(LRM + "abc") == ["M", "L", "L", "L"]
    out = tag_lines(LRM + "هيدا c'est", "ltr")
    assert out.count(LRM) == 1  # an existing mark is not doubled
    assert FONT_L in out


def test_caption_track_dir_is_majority() -> None:
    words = [{"id": f"w{i}", "source": "s", "seg": 0, "text": t, "start_ms": i * 300, "end_ms": i * 300 + 250}
             for i, t in enumerate("this is تمام يا زلمة".split())]
    clips = [{"source": "s", "in_ms": 0, "out_ms": 5000}]
    caps = captions_from_words(words, clips, "s", max_words=5)
    assert [c["dir"] for c in caps] == [majority_dir(c["text"]) for c in caps]
    assert any(c["dir"] == "rtl" and c["text"].startswith("this") for c in caps)
