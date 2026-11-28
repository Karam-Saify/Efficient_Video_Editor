"""S-20: overlay rendering (src/render/overlay.py): ASS styles + Dialogue lines on a layer above the captions,
EXP-008 font pair, Encoding -1 (E6, RTL-safe), deterministic; libass draws them (ffmpeg smoke, skipped without it)."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

from src.render import build_command, write_ass
from src.render.adapter import to_render_model
from src.render.fontrun import UnsupportedCharacter
from src.render.overlay import OVERLAY_POSITIONS, OVERLAY_STYLES, overlay_events, overlay_model

ROOT = Path(__file__).resolve().parents[1]


def tl_with(overlays: list[dict[str, Any]] | None, captions: bool = True) -> dict[str, Any]:
    tracks: dict[str, Any] = {"video": [{"id": "c1", "source": "srcA", "in_ms": 0, "out_ms": 4000}]}
    if captions:
        tracks["captions"] = [{"id": "t1", "text": "مرحبا", "start_ms": 0, "end_ms": 1000, "dir": "rtl"}]
    if overlays is not None:
        tracks["overlays"] = overlays
    return {"version": "0.1", "canvas": {"width": 1080, "height": 1920, "fps": 30}, "target_duration_ms": 4000,
            "sources": [{"id": "srcA", "path": "tests/fixtures/media/src_a.txt", "duration_ms": 10000}],
            "tracks": tracks}


OVS = [{"id": "o1", "text": "خصم 50% Today", "start_ms": 0, "end_ms": 2000, "position": "top"},
       {"id": "o2", "text": "Link\nفي البايو", "start_ms": 1500, "end_ms": 4000, "position": "bottom",
        "style": "badge"}]


def ass_text(tmp_path: Path, tl: dict[str, Any]) -> str:
    p = tmp_path / "x.ass"
    write_ass(to_render_model(tl), p)
    return p.read_text(encoding="utf-8")


def test_adapter_passes_overlays_in_seconds_with_default_style() -> None:
    m = to_render_model(tl_with(OVS))
    assert m["overlays"] == [
        {"text": "خصم 50% Today", "start": 0.0, "end": 2.0, "position": "top", "style": "title"},
        {"text": "Link\nفي البايو", "start": 1.5, "end": 4.0, "position": "bottom", "style": "badge"},
    ]
    assert "overlays" not in to_render_model(tl_with(None)) and overlay_model(tl_with([])) == []


def test_no_overlays_leaves_the_caption_ass_unchanged(tmp_path: Path) -> None:
    assert ass_text(tmp_path, tl_with(None)) == ass_text(tmp_path, tl_with([]))
    assert "ov_" not in ass_text(tmp_path, tl_with(None))


def test_styles_use_the_font_pair_regular_and_auto_direction(tmp_path: Path) -> None:
    ass = ass_text(tmp_path, tl_with(OVS))
    styles = [ln[len("Style: "):].split(",") for ln in ass.splitlines() if ln.startswith("Style: ov_")]
    assert [s[0] for s in styles] == [f"ov_{n}" for n in OVERLAY_STYLES]
    assert all(s[1] == "Noto Sans Arabic" and s[7] == "0" and s[-1] == "-1" for s in styles)


def test_events_are_layer_1_with_position_tag_and_font_runs(tmp_path: Path) -> None:
    ass = ass_text(tmp_path, tl_with(OVS))
    ev = [ln for ln in ass.splitlines() if ln.startswith("Dialogue: 1,")]
    an, mv = OVERLAY_POSITIONS["top"]
    assert ev[0] == (f"Dialogue: 1,0:00:00.00,0:00:02.00,ov_title,,0,0,{mv},,{{\\an{an}}}"
                     "خصم {\\fnNoto Sans}50% Today")
    an, mv = OVERLAY_POSITIONS["bottom"]
    assert ev[1] == (f"Dialogue: 1,0:00:01.50,0:00:04.00,ov_badge,,0,0,{mv},,{{\\an{an}}}"
                     "{\\fnNoto Sans}Link\\N{\\fnNoto Sans Arabic}في البايو")
    assert sum(ln.startswith("Dialogue: 0,") for ln in ass.splitlines()) == 1  # the caption stays on layer 0


def test_overlays_render_without_captions(tmp_path: Path) -> None:
    tl = tl_with(OVS[:1], captions=False)
    m = to_render_model(tl)
    assert "captions" not in m
    ass = ass_text(tmp_path, tl)
    assert sum(ln.startswith("Dialogue:") for ln in ass.splitlines()) == 1
    cmd = build_command(m, tmp_path / "o.mp4", tmp_path / "x.ass", "veryfast", 20)
    assert "ass=filename=" in cmd[cmd.index("-filter_complex") + 1]


def test_every_position_is_a_distinct_anchor() -> None:
    assert set(OVERLAY_POSITIONS) == {"top", "upper_third", "center", "lower_third", "bottom"}
    assert len(set(OVERLAY_POSITIONS.values())) == len(OVERLAY_POSITIONS)
    assert all(an in (2, 5, 8) for an, _ in OVERLAY_POSITIONS.values())


def test_unsafe_text_fails_loudly() -> None:
    for bad in ("{\\b1}", "שלום"):
        with pytest.raises((ValueError, UnsupportedCharacter)):
            overlay_events([{"text": bad, "start": 0.0, "end": 1.0, "position": "top", "style": "title"}])


def test_ass_is_byte_identical_across_runs(tmp_path: Path) -> None:
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir()
    b.mkdir()
    assert ass_text(a, tl_with(OVS)).encode() == ass_text(b, tl_with(OVS)).encode()


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg not installed")
def test_libass_draws_the_overlay_deterministically(tmp_path: Path) -> None:
    """Burn the ASS onto a black 1080x1920 frame twice (same framemd5) and once without overlays (different)."""
    def frame_md5(tl: dict[str, Any], name: str) -> str:
        ass = tmp_path / f"{name}.ass"
        write_ass(to_render_model(tl), ass)
        r = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=black:s=1080x1920:r=30:d=0.1",
                            "-vf", f"ass=filename='{ass}':shaping=complex", "-frames:v", "1", "-f", "framemd5", "-"],
                           check=True, capture_output=True, text=True)
        return [ln for ln in r.stdout.splitlines() if not ln.startswith("#")][-1].split(",")[-1].strip()

    with_ov, again = frame_md5(tl_with(OVS[:1]), "a"), frame_md5(tl_with(OVS[:1]), "b")
    without = frame_md5(tl_with(None), "c")
    assert with_ov == again
    assert with_ov != without
