"""S-19: still-image sources (schema `sources[].kind = "image"` + `sources[].still`, validator, src/render/stills.py).

Fixtures: tests/fixtures/stills/{valid,invalid,media}. The two PNGs are synthetic gradients built by
`synthetic_png` below (no rights question); a test pins their bytes to that generator.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import struct
import subprocess
import zlib
from pathlib import Path
from typing import Any

import pytest

from src.render import build_command, render
from src.render import stills
from src.render.adapter import to_render_model
from src.validate import validate

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures" / "stills"
VALID = sorted((FIX / "valid").glob("*.json"))
INVALID_EXPECTED = {  # fixture -> exact [(code, path)]
    "s_i1_kind_unknown.json": [("E_SCHEMA", "/sources/0/kind")],
    "s_i2_image_has_audio.json": [("E_SCHEMA", "/sources/0/has_audio")],
    "s_i3_still_on_video.json": [("E_SCHEMA", "/sources/0")],
    "s_i4_fit_unknown.json": [("E_SCHEMA", "/sources/0/still/fit")],
    "s_i5_ken_burns_not_bool.json": [("E_SCHEMA", "/sources/0/still/ken_burns")],
    "s_i6_still_extra_key.json": [("E_SCHEMA", "/sources/0/still")],
    "s_i7_image_kind_on_non_image_file.json": [("E_SOURCE_KIND", "/sources/0/path")],
    "s_i8_video_kind_on_image_file.json": [("E_SOURCE_KIND", "/sources/0/path")],
    "s_i9_hold_past_duration.json": [("E_RANGE", "/tracks/video/0/out_ms")],
}
HAS_FFMPEG = shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None


def load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def synthetic_png(w: int, h: int) -> bytes:
    """Deterministic RGB gradient PNG (red rises left to right, green top to bottom)."""
    raw = b"".join(b"\x00" + bytes(v for x in range(w) for v in (x * 255 // (w - 1), y * 255 // (h - 1), 128))
                   for y in range(h))

    def chunk(t: bytes, d: bytes) -> bytes:
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


# --- fixtures + validator ------------------------------------------------------------------------------------

def test_fixture_counts_meet_schema_first_rule() -> None:
    assert len(VALID) >= 5 and len(INVALID_EXPECTED) >= 5
    assert sorted(p.name for p in (FIX / "invalid").glob("*.json")) == sorted(INVALID_EXPECTED)


@pytest.mark.parametrize("name, w, h", [("landscape_64x36.png", 64, 36), ("portrait_36x64.png", 36, 64)])
def test_media_is_the_synthetic_generator_output(name: str, w: int, h: int) -> None:
    assert (FIX / "media" / name).read_bytes() == synthetic_png(w, h)


@pytest.mark.parametrize("path", VALID, ids=lambda p: p.name)
def test_valid_fixture_has_no_issues(path: Path) -> None:
    assert validate(load(path), base_dir=ROOT) == []


@pytest.mark.parametrize("name", sorted(INVALID_EXPECTED))
def test_invalid_fixture_gives_exact_issue(name: str) -> None:
    got = [(e.code, e.path) for e in validate(load(FIX / "invalid" / name), base_dir=ROOT)]
    assert got == INVALID_EXPECTED[name]


def test_existing_video_fixtures_stay_valid() -> None:
    """Additive: no `kind` means video, and the old fixtures keep validating."""
    for p in sorted((ROOT / "tests" / "fixtures" / "timelines" / "valid").glob("*.json")):
        assert validate(load(p), base_dir=ROOT) == [], p.name


@pytest.mark.parametrize("path, image", [("a/b.png", True), ("a/b.JPG", True), ("x.jpeg", True), ("x.webp", True),
                                         ("x.mp4", False), ("x.txt", False), ("png", False)])
def test_image_extension(path: str, image: bool) -> None:
    assert stills.has_image_extension(path) is image


# --- adapter + ffmpeg graph ----------------------------------------------------------------------------------

def _model(name: str) -> dict[str, Any]:
    return to_render_model(load(FIX / "valid" / name))


def test_adapter_marks_images_silent_and_defaults() -> None:
    m = _model("s_v4_mixed_video_and_image.json")
    assert m["sources"]["v1"]["kind"] == "video" and m["sources"]["v1"]["has_audio"] is True
    assert m["sources"]["p1"] == {"path": "tests/fixtures/stills/media/landscape_64x36.png", "duration": 5.0,
                                  "has_audio": False, "kind": "image", "fit": "fill", "ken_burns": False}


def test_image_input_is_looped_at_canvas_fps_for_its_duration() -> None:
    cmd = build_command(_model("s_v1_single_image_default_fill.json"), Path("o.mp4"), None, "ultrafast", 20)
    i = cmd.index("tests/fixtures/stills/media/landscape_64x36.png")
    assert cmd[i - 7:i + 1] == ["-loop", "1", "-framerate", "30", "-t", "5.000", "-i", cmd[i]]


def test_video_input_is_unchanged() -> None:
    cmd = build_command(_model("s_v4_mixed_video_and_image.json"), Path("o.mp4"), None, "ultrafast", 20)
    i = cmd.index("tests/fixtures/media/src_a.txt")
    assert cmd[i - 1] == "-i" and cmd[i - 2] == "error" or cmd[i - 2] == "-y"


def _graph(name: str) -> str:
    cmd = build_command(_model(name), Path("o.mp4"), None, "ultrafast", 20)
    return cmd[cmd.index("-filter_complex") + 1]


def test_fill_crops_and_fit_pads() -> None:
    g = _graph("s_v2_fit_and_fill.json")
    fit, fill = g.split(";")[0], g.split(";")[2]
    assert "force_original_aspect_ratio=decrease" in fit and "pad=1080:1920" in fit
    assert "force_original_aspect_ratio=increase" in fill and "crop=1080:1920" in fill
    assert "zoompan" not in g  # Ken Burns is off by default


def test_ken_burns_is_opt_in_and_uses_code_computed_frame_count() -> None:
    g = _graph("s_v3_ken_burns.json")
    assert g.count("zoompan=") == 2
    assert f"*on/{2 * 30 - 1}" in g  # 2000 ms at 30 fps = 60 frames, zoom reaches the end on frame 59
    assert f"1+{stills.KEN_BURNS_END_ZOOM - 1:.4f}" in g and "s=1080x1920" in g and "fps=30" in g


def test_image_clips_use_silence() -> None:
    g = _graph("s_v1_single_image_default_fill.json")
    assert "[1:a]atrim=duration=3.0" in g and "[0:a]" not in g


def test_frame_count_is_integer_code_arithmetic() -> None:
    assert stills.frame_count(0.0, 2.0, 30) == 60
    assert stills.frame_count(0.5, 2.5, 30) == 60
    assert stills.frame_count(0.0, 0.01, 30) == 1


# --- real render (ffmpeg) ------------------------------------------------------------------------------------

def _probe(path: Path) -> dict[str, Any]:
    out = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries",
                          "stream=codec_type,width,height,nb_read_frames,r_frame_rate", "-of", "json", str(path)],
                         check=True, capture_output=True, text=True).stdout
    return {s["codec_type"]: s for s in json.loads(out)["streams"]}


def _gray_frame(path: Path, w: int = 1080, h: int = 1920) -> bytes:
    return subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-frames:v", "1", "-f", "rawvideo",
                           "-pix_fmt", "gray", "-"], check=True, capture_output=True).stdout


def _short(name: str, ms: int) -> dict[str, Any]:
    tl = load(FIX / "valid" / name)
    for c in tl["tracks"]["video"]:
        c["out_ms"] = c["in_ms"] + ms
    tl["target_duration_ms"] = ms * len(tl["tracks"]["video"])
    return tl


@pytest.mark.skipif(not HAS_FFMPEG, reason="ffmpeg/ffprobe not installed")
def test_render_fit_and_fill_1080x1920_exact_frames_and_deterministic(tmp_path: Path, monkeypatch:
                                                                      pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(ROOT)
    tl = _short("s_v2_fit_and_fill.json", 500)
    a = render(tl, tmp_path / "a.mp4", preset="ultrafast")
    b = render(tl, tmp_path / "b.mp4", preset="ultrafast")
    assert hashlib.sha256(a.read_bytes()).hexdigest() == hashlib.sha256(b.read_bytes()).hexdigest()
    p = _probe(a)
    assert (p["video"]["width"], p["video"]["height"], p["video"]["r_frame_rate"]) == (1080, 1920, "30/1")
    assert int(p["video"]["nb_read_frames"]) == 30 and "audio" in p
    first = _gray_frame(a)  # clip 1 is `fit`: a 64x36 landscape scaled to 1080x608, black bars above/below
    assert len(first) == 1080 * 1920
    assert max(first[10 * 1080:11 * 1080]) < 20  # row 10: pad
    assert min(first[960 * 1080 + 100:960 * 1080 + 980]) > 40  # middle row: the picture


@pytest.mark.skipif(not HAS_FFMPEG, reason="ffmpeg/ffprobe not installed")
def test_render_ken_burns_zooms_in(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(ROOT)
    tl = _short("s_v3_ken_burns.json", 500)
    tl["sources"] = tl["sources"][:1]
    tl["tracks"]["video"] = tl["tracks"]["video"][:1]
    tl["target_duration_ms"] = 500
    out = render(tl, tmp_path / "kb.mp4", preset="ultrafast")
    assert int(_probe(out)["video"]["nb_read_frames"]) == 15
    frames = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out), "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                            check=True, capture_output=True).stdout
    size = 1080 * 1920
    f0, f_last = frames[:size], frames[-size:]
    assert f0 != f_last  # the picture moved
    # zooming in on a left-to-right gradient narrows the brightness range across the middle row
    row = 960 * 1080
    assert max(f_last[row:row + 1080]) - min(f_last[row:row + 1080]) < max(f0[row:row + 1080]) - min(f0[row:row + 1080])
