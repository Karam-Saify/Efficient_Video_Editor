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


# ---- ASS level ---------------------------------------------------------------------------------------------------
import re  # noqa: E402

from src.bidi import first_strong_dir  # noqa: E402
from src.captions import captions_from_words  # noqa: E402
from src.render import write_ass  # noqa: E402
from src.render.adapter import to_render_model  # noqa: E402
from src.render.animate import karaoke_events, tokens, word_bounds  # noqa: E402
from src.render.fontrun import tag_lines  # noqa: E402

LINES = {"ar": "السعر الحقيقي هون", "ar_en": "شوفوا الـ Lexus الجديدة", "arabizi": "yalla 3al shop",
         "ar_fr": "هيدا c'est parfait"}
TAG = re.compile(r"\{[^}]*\}")


def _events(path: Path) -> list[tuple[str, str, str]]:
    out = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        if ln.startswith("Dialogue:"):
            f = ln.split(",", 9)
            out.append((f[1], f[2], f[9]))
    return out


@pytest.mark.parametrize("kind", list(LINES))
def test_karaoke_keeps_every_word_whole_and_the_line_identical(kind: str) -> None:
    text = LINES[kind]
    evs = karaoke_events({"start_ms": 0, "end_ms": 2000, "text": text}, tag_lines(text), "#FFFFFF", "#FFD400")
    assert len(evs) == len(text.split())
    for k, (_, _, t) in enumerate(evs):
        assert TAG.sub("", t) == text  # same string every event: same shaping, same bidi order, no jitter
        hl = re.search(r"\{\\1c&H00D4FF&\}(.*?)\{\\1c&HFFFFFF&\}", t).group(1)
        assert TAG.sub("", hl) == text.split()[k]  # tags only at word boundaries: Arabic letters stay joined
    assert [e[0] for e in evs] == sorted(e[0] for e in evs) and evs[0][0] == 0 and evs[-1][1] == 2000
    assert all(a[1] == b[0] for a, b in zip(evs, evs[1:], strict=False))  # no gap, no overlap


def test_karaoke_uses_asr_word_times_and_falls_back_to_char_split() -> None:
    item = {"start_ms": 1000, "end_ms": 2000, "words": [{"text": "a", "start_ms": 1000, "end_ms": 1100},
                                                        {"text": "bbb", "start_ms": 1700, "end_ms": 2000}]}
    assert word_bounds(item, ["a", "bbb"]) == [1000, 1700, 2000]
    assert word_bounds({"start_ms": 0, "end_ms": 400}, ["a", "bbb"]) == [0, 100, 400]
    assert tokens("a\\Nb {\\fnX Y}c") == [("word", "a"), ("sep", "\\N"), ("word", "b"), ("sep", " "),
                                          ("word", "{\\fnX Y}c")]


@pytest.mark.parametrize("anim,needle", [("pop", "\\t(0,80,"), ("fade", "\\fad(120,80)"),
                                         ("slide_up", "\\move(540,1640,540,1600,0,180)"), ("none", None)])
def test_ass_animation_prefix(tmp_path: Path, anim: str, needle: str | None) -> None:
    tl = read_json(FIX / "valid" / "av1_none.json")
    tl["caption_animation"] = {"type": anim}
    write_ass(to_render_model(tl), tmp_path / "a.ass")
    evs = _events(tmp_path / "a.ass")
    assert len(evs) == 3
    for _, _, t in evs:
        assert (needle in t) if needle else not any(x in t for x in ("\\t(", "\\fad", "\\move"))


def test_ass_karaoke_from_fixture_words_and_contrast(tmp_path: Path) -> None:
    tl = read_json(FIX / "valid" / "av3_karaoke_words.json")
    tl["caption_layout"] = {"position": "bottom", "contrast": {"band_luma": 0.8, "text": "#111111",
                                                               "outline": "#FFFFFF", "highlight": "#D00000"}}
    write_ass(to_render_model(tl), tmp_path / "k.ass")
    evs = _events(tmp_path / "k.ass")
    assert [(s, e) for s, e, _ in evs][:3] == [("0:00:00.00", "0:00:00.80"), ("0:00:00.80", "0:00:01.80"),
                                               ("0:00:01.80", "0:00:02.60")]
    assert len(evs) == 7 and all("&H0000D0&" in t for _, _, t in evs)
    style = next(ln for ln in (tmp_path / "k.ass").read_text().splitlines() if ln.startswith("Style: clean"))
    assert ",&H00111111,&H000000FF,&H00FFFFFF," in style and style.endswith(",-1")  # Encoding -1 kept


def test_every_preset_has_an_edge_for_readability() -> None:
    from src.presets import CAPTION_PRESETS

    for st in CAPTION_PRESETS.values():
        assert st["outline_alpha"] <= 64 and (st["border_style"] == 3 or (st["outline"] >= 7 and st["shadow"] >= 3))


def test_captions_from_words_can_carry_word_times() -> None:
    words = [{"id": f"w{i}", "source": "s", "seg": 0, "text": t, "start_ms": a, "end_ms": b}
             for i, (t, a, b) in enumerate([("هيدا", 100, 400), ("c'est", 450, 700), ("parfait", 650, 1200)])]
    clips = [{"source": "s", "in_ms": 0, "out_ms": 2000}]
    (cap,) = captions_from_words(words, clips, "s", words_out=True)
    assert cap["words"] == [{"text": "هيدا", "start_ms": 100, "end_ms": 400},
                            {"text": "c'est", "start_ms": 450, "end_ms": 700},
                            {"text": "parfait", "start_ms": 650, "end_ms": 1200}]
    assert "words" not in captions_from_words(words, clips, "s")[0]
    assert first_strong_dir(cap["text"]) == "rtl" and cap["dir"] == "ltr"  # H-0058: majority script (Latin)
