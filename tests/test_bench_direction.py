"""H-0051: bench.direction_eval on hand-built AR-EN / AR-FR / Arabizi lines (correct + reversed cases)."""
from __future__ import annotations

import pytest

from bench.direction_eval import evaluate_lines, is_mixed, line_correct, majority_base, rendered_base, visual_order

RLM, FSI, PDI = "‏", "⁨", "⁩"


# ---- the bidi subset itself ----
def test_visual_pure_ltr_and_rtl():
    assert visual_order("abc", "ltr") == "abc"
    assert visual_order("ابت", "rtl") == "تبا"


def test_visual_numbers_in_rtl_paragraph():
    # EN digits keep LTR order inside an RTL paragraph (W/I rules, level 2)
    assert visual_order("رقم 123", "rtl") == "123 مقر"


def test_visual_latin_run_in_rtl_paragraph():
    assert visual_order("قل hi", "rtl") == "hi لق"
    assert visual_order("قل hi", "ltr") == "لق hi"


def test_rendered_base_skips_isolate_content_and_honours_marks():
    assert rendered_base("download بدي") == "ltr"
    assert rendered_base(RLM + "download بدي") == "rtl"
    assert rendered_base(FSI + "download" + PDI + " بدي") == "rtl"
    assert rendered_base("123 ...") == "ltr"  # no strong character: libass/FriBidi default LTR


# ---- mixed-script detection ----
def test_is_mixed():
    assert is_mixed("بدي download")
    assert not is_mixed("kifak 3amel eh")  # pure Arabizi: Latin only
    assert not is_mixed("كيفك اليوم")
    assert not is_mixed("123 !!")


# ---- hand-built lines ----
CASES = [
    # (tag, line, expected correct)
    ("ar_en", "بدي اعمل download هلق", True),
    ("ar_en", "download بدي اعمل هلق", False),  # first strong Latin, majority Arabic: renderer picks LTR
    ("ar_en", RLM + "download بدي اعمل هلق", True),  # RLM fixes the base direction
    ("ar_en", FSI + "download" + PDI + " بدي اعمل هلق", True),  # isolated Latin word is skipped by P2
    ("ar_fr", "كتير merci حبيبي", True),
    ("ar_fr", "merci كتير حبيبي", False),
    ("arabizi", "yalla نروح ya habibi", True),  # majority Latin -> LTR expected, first strong Latin
    ("arabizi", "نروح yalla ya habibi", False),  # first strong Arabic, majority Latin
]


@pytest.mark.parametrize("tag,line,ok", CASES)
def test_line_correct(tag, line, ok):
    assert line_correct(line) is ok


def test_single_script_line_is_always_in_order():
    # not mixed -> excluded from the KPI, but trivially correct
    assert line_correct("kifak 3amel eh") is True


def test_evaluate_lines_counts_only_mixed():
    lines = [c[1] for c in CASES] + ["kifak 3amel eh", "كيفك اليوم"]
    r = evaluate_lines(lines)
    assert r["lines_total"] == 10
    assert r["lines_mixed"] == 8
    assert r["lines_correct"] == 5
    assert r["pct_correct"] == pytest.approx(62.5)


def test_evaluate_lines_none_mixed_is_not_measured():
    r = evaluate_lines(["kifak", "كيفك"])
    assert r["lines_mixed"] == 0 and r["pct_correct"] is None


def test_embeddings_are_flagged_unsupported():
    r = evaluate_lines(["‫download بدي‬"])
    assert r["lines_unsupported"] == 1 and r["lines_mixed"] == 0


# ---- oracle: the same libfribidi that libass uses (skipped where the shared library is absent) ----
ORACLE_LINES = [c[1] for c in CASES] + [
    "رقم 123", "قل hi", "سعر 25.5$ اليوم", "iPhone 15 Pro جديد", "هيدا (test) منيح", "C'est بدي ça ok",
    "بدي 50% discount", "⁧بدي⁩ ok then", "ok ⁦hi ⁧يلا⁩⁩ خلص"]


def _fribidi_visual(text: str, base: str) -> str:
    import ctypes
    import ctypes.util
    import unicodedata
    name = ctypes.util.find_library("fribidi")
    if not name:
        pytest.skip("libfribidi not installed")
    lib = ctypes.CDLL(name)
    n = len(text)
    arr = (ctypes.c_uint32 * n)(*map(ord, text))
    out = (ctypes.c_uint32 * n)()
    v2l = (ctypes.c_int * n)()
    pt = ctypes.c_uint32(0x111 if base == "rtl" else 0x110)  # FRIBIDI_PAR_RTL / _LTR
    lib.fribidi_log2vis(arr, n, ctypes.byref(pt), out, None, v2l, None)
    return "".join(text[i] for i in v2l if unicodedata.category(text[i]) != "Cf")


@pytest.mark.parametrize("line", ORACLE_LINES)
@pytest.mark.parametrize("base", ["ltr", "rtl"])
def test_visual_order_matches_libfribidi(line, base):
    assert visual_order(line, base) == _fribidi_visual(line, base)


def test_majority_is_by_strong_character_count_not_words():
    # Documented definition (same as src.bidi.text_dir): 7 Arabic letters vs 8 Latin -> LTR expected, so a
    # renderer that starts RTL is judged wrong although 2 of 3 words are Arabic. Open question for research-lead
    # (H-0051 return): word-count majority would judge this line correct.
    assert majority_base("بدي اعمل download") == "ltr"
    assert line_correct("بدي اعمل download") is False
