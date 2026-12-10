"""H-0051: bench.normalize_ar rules (one test per rule) and bench.asr_eval WER/CER against hand-computed values."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from bench.asr_eval import cer, edit_distance, evaluate, parse_srt, transcript_text, wer
from bench.normalize_ar import normalize

FIX = Path(__file__).resolve().parents[1] / "bench" / "fixtures" / "smoke"


# ---- normaliser: one test per rule ----
@pytest.mark.parametrize("src", ["أكل", "إكل", "آكل", "ٱكل"])
def test_alef_forms_to_bare_alef(src):
    assert normalize(src) == "اكل"


def test_alef_maqsura_to_ya():
    assert normalize("على") == "علي"


def test_ta_marbuta_to_ha():
    assert normalize("مدرسة") == "مدرسه"


def test_diacritics_stripped_full_range():
    marks = "".join(chr(c) for c in range(0x064B, 0x0653)) + "ٰ"
    assert normalize("ك" + marks + "تب") == "كتب"


def test_tatweel_stripped():
    assert normalize("كـــتب") == "كتب"


def test_punctuation_removed_arabic_and_latin():
    assert normalize("شو؟ يلا، نروح! ok.") == "شو يلا نروح ok"


def test_latin_lowercased():
    assert normalize("Bonjour CA VA") == "bonjour ca va"


def test_whitespace_collapsed_and_trimmed():
    assert normalize("  كيفك \t\n  habibi  ") == "كيفك habibi"


def test_invisible_format_chars_removed():
    # RLM / LRM / isolates are layout marks, not words: a caption with direction marks must score like one without.
    assert normalize("‏يلا⁦ ok⁩") == "يلا ok"


def test_digits_kept_for_arabizi():
    assert normalize("3am b2oul") == "3am b2oul"


def test_normalize_is_idempotent():
    s = "أهلاً وسهلاً بِكُم، Ça va?"
    assert normalize(normalize(s)) == normalize(s)


# ---- edit distance, WER, CER (hand-computed) ----
def test_edit_distance_basic():
    assert edit_distance(list("kitten"), list("sitting")) == 3
    assert edit_distance([], list("abc")) == 3
    assert edit_distance(list("abc"), []) == 3


def test_wer_hand_computed():
    # ref 4 words; hyp: 1 substitution (ذهب->راح), 1 deletion (اليوم) -> 2/4
    e, n = wer("انا ذهب الى اليوم", "انا راح الى")
    assert (e, n) == (2, 4)


def test_wer_after_normalisation_is_zero_for_spelling_variants():
    e, n = wer("إلى المدرسة", "الي المدرسه")
    assert (e, n) == (0, 2)


def test_cer_hand_computed():
    # normalised ref "abc de" (6 chars incl. space), hyp "abd de": 1 substitution
    assert cer("ABC de", "abd de") == (1, 6)


def test_wer_empty_reference_raises():
    with pytest.raises(ValueError):
        wer("", "anything")


# ---- hypothesis parsing ----
def test_parse_srt_strips_tags_and_indices():
    srt = "1\n00:00:00,000 --> 00:00:01,000\n<i>Hello</i> {\\an8}world\n\n2\n00:00:01,000 --> 00:00:02,000\nيلا\n"
    assert parse_srt(srt) == ["Hello world", "يلا"]


def test_transcript_text_joins_segments():
    t = {"segments": [{"text": " a b"}, {"text": "c "}]}
    assert transcript_text(t) == "a b c"


# ---- evaluate on the smoke fixture ----
def test_evaluate_smoke_fixture_matches_hand_values():
    res = evaluate(FIX / "testset", FIX / "hyp", FIX / "competitors", split="dev")
    sysrows = {(r["system"], r["clip_id"]): r for r in res["clips"]}
    # c01 lebanese_ar: ref "كيفك اليوم حبيبي" (3 words), ours "كيفك اليوم حبيبى" -> ى==ي after norm -> 0 errors
    assert sysrows[("ours", "c01")]["wer"] == 0.0
    # capcut c01: "كيف اليوم" -> 1 sub + 1 del = 2/3
    assert sysrows[("capcut", "c01")]["word_errors"] == 2
    assert sysrows[("capcut", "c01")]["ref_words"] == 3
    # the held-out clip never appears in a dev evaluation (H-0054: fixture splits swapped, default split = dev)
    assert all(r["clip_id"] != "c04" for r in res["clips"])
    # per-tag is corpus-level (sum errors / sum ref words)
    tag = {(t["system"], t["tag"]): t for t in res["tags"]}
    assert tag[("capcut", "lebanese_ar")]["wer"] == pytest.approx(2 / 3)
    # missing hypothesis is reported, not silently scored
    assert any(r["status"] == "missing" for r in res["clips"])


def test_evaluate_refuses_empty_labels(tmp_path):
    ts = tmp_path / "testset"
    ts.mkdir()
    (ts / "MANIFEST.csv").write_text((FIX / "testset" / "MANIFEST.csv").read_text(encoding="utf-8"), encoding="utf-8")
    (ts / "LABELS_dev.csv").write_text("clip_id,start_s,end_s,text\n", encoding="utf-8")
    with pytest.raises(ValueError, match="LABELS_dev.csv is empty"):
        evaluate(ts, FIX / "hyp", FIX / "competitors", split="dev")


def test_fixture_hypothesis_is_transcript_json():
    d = json.loads((FIX / "hyp" / "ours" / "c01.json").read_text(encoding="utf-8"))
    assert "segments" in d
