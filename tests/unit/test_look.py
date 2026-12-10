"""H-0048: timeline `look` + `caption_layout` (schema, validator, render graph) and src/look.py (code-only numbers)."""
from __future__ import annotations

import copy
import subprocess
from pathlib import Path
from typing import Any

import pytest

from src.common import ROOT, read_json
from src.look import BANDS, LOOK_PRESETS, look_values, measure, pick_band
from src.validate import validate

FIX = ROOT / "tests" / "fixtures" / "timelines" / "look"
VALID = sorted((FIX / "valid").glob("*.json"))
INVALID = sorted((FIX / "invalid").glob("*.json"))


def test_fixture_counts() -> None:
    assert len(VALID) >= 5 and len(INVALID) >= 5


@pytest.mark.parametrize("path", VALID, ids=lambda p: p.name)
def test_valid_look_fixture_passes(path: Path) -> None:
    assert validate(read_json(path), base_dir=ROOT) == []


@pytest.mark.parametrize("path", INVALID, ids=lambda p: p.name)
def test_invalid_look_fixture_is_a_coded_schema_error(path: Path) -> None:
    issues = validate(read_json(path), base_dir=ROOT)
    assert issues and {i.code for i in issues} == {"E_SCHEMA"}
    assert all(i.path.startswith(("/look", "/caption_layout")) for i in issues)


@pytest.mark.parametrize("preset", LOOK_PRESETS)
@pytest.mark.parametrize("stats", [{"mean_luma": 0.2, "contrast": 0.1}, {"mean_luma": 0.5, "contrast": 0.25},
                                   {"mean_luma": 0.9, "contrast": 0.05}])
@pytest.mark.parametrize("strength", [0, 37, 100])
def test_look_values_always_fit_the_schema(preset: str, stats: dict[str, float], strength: int) -> None:
    tl = read_json(VALID[0])
    v = look_values(preset, strength, stats)
    tl["look"] = {"preset": preset, "strength": strength, "eq": v["eq"], "denoise": v["denoise"],
                  **({"temperature_k": v["temperature_k"]} if "temperature_k" in v else {})}
    assert validate(tl, base_dir=ROOT) == []
    assert v == look_values(preset, strength, stats)  # deterministic


def test_look_values_direction() -> None:
    dark = {"mean_luma": 0.25, "contrast": 0.12}
    a0, a = look_values("auto", 0, dark), look_values("auto", 100, dark)
    assert a0["eq"] == {"brightness": 0, "contrast": 1, "saturation": 1, "gamma": 1} and a["why"] == "dark"
    assert a["eq"]["gamma"] > 1 and a["eq"]["contrast"] > 1
    assert look_values("auto", 100, {"mean_luma": 0.48, "contrast": 0.22})["why"] == "ok"
    assert look_values("warm", 100, dark)["temperature_k"] < 6500 < look_values("cool", 100, dark)["temperature_k"]
    assert look_values("brighter", 100, {"mean_luma": 0.5, "contrast": 0.2})["eq"]["gamma"] > 1.2
    with pytest.raises(ValueError):
        look_values("vivid", 50, dark)


def test_pick_band_prefers_bottom_unless_another_is_clearly_cleaner() -> None:
    assert pick_band({"top": 0.0, "middle": 0.0, "bottom": 0.005}) == "bottom"
    assert pick_band({"top": 0.01, "middle": 0.0, "bottom": 0.2}) == "top"
    assert pick_band({"top": 0.2, "middle": 0.01, "bottom": 0.2}) == "middle"


def _text_clip(path: Path, text_y: float) -> Path:
    """Moving noise footage with static white text burned in at `text_y` (fraction of height)."""
    y = int(640 * text_y)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=360x640:rate=30:d=4",
                    "-vf", f"drawbox=x=40:y={y - 30}:w=280:h=60:color=black@1:t=fill,"
                    f"drawtext=text='PRICE 8000':fontcolor=white:fontsize=40:x=50:y={y - 20}",
                    "-c:v", "libx264", "-preset", "ultrafast", str(path)], check=True)
    return path


@pytest.mark.parametrize(("text_y", "not_band"), [(0.78, "bottom"), (0.18, "top")])
def test_measure_finds_burned_in_text_band(tmp_path: Path, text_y: float, not_band: str) -> None:
    m = measure(_text_clip(tmp_path / "t.mp4", text_y))
    worst = max(m["bands"], key=m["bands"].get)
    assert worst == not_band and pick_band(m["bands"]) != not_band
    assert set(m["bands"]) == set(BANDS) and 0 <= m["mean_luma"] <= 1
    assert measure(tmp_path / "t.mp4") == m  # same file -> same numbers


def _with(tl: dict[str, Any], **kw: Any) -> dict[str, Any]:
    out = copy.deepcopy(tl)
    out.update(kw)
    return out


def test_render_graph_applies_look_once_before_zoom_and_moves_captions(tmp_path: Path,
                                                                        monkeypatch: pytest.MonkeyPatch) -> None:
    import src.render as render_mod

    monkeypatch.chdir(ROOT)
    calls: list[list[str]] = []
    monkeypatch.setattr(render_mod.subprocess, "run", lambda cmd, check: calls.append(cmd))
    tl = read_json(FIX / "valid" / "lv5_look_and_caption_middle.json")
    tl["tracks"]["effects"] = [{"type": "zoom", "target": "c1", "at_ms": 1000, "duration_ms": 800, "scale": 1.15}]
    tl["look"]["temperature_k"] = 5000
    render_mod.render(tl, tmp_path / "o.mp4", size=(540, 960))
    graph = calls[0][calls[0].index("-filter_complex") + 1]
    assert graph.count("eq=brightness=") == 1 and graph.count("hqdn3d") == 1
    assert "[vc]hqdn3d=1.5:1.5:3:3,eq=brightness=0.02:contrast=1.05:saturation=1.05:gamma=1.12," \
           "lutyuv=u=val-6:v=val+6[vl]" in graph
    assert graph.index("[vl]") < graph.index("split[zb0]")
    ass = (tmp_path / "o.ass").read_text(encoding="utf-8")
    styles = [ln for ln in ass.splitlines() if ln.startswith("Style:")]
    assert styles and all(",5,60,60,0,-1" in s for s in styles)  # middle: alignment 5, MarginV 0
    calls.clear()
    render_mod.render(read_json(ROOT / "tests" / "fixtures" / "timelines" / "valid" / "v3_captions_rtl_ltr.json"),
                      tmp_path / "p.mp4")
    assert "eq=" not in calls[0][calls[0].index("-filter_complex") + 1]  # no look -> graph unchanged


def test_real_render_warm_is_warmer_than_cool(tmp_path: Path) -> None:
    """Real FFmpeg run of the look chain on a grey clip: warm pushes red over blue, cool the reverse."""
    import numpy as np

    from src.render import build_command
    from src.render.adapter import to_render_model

    clip = tmp_path / "g.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=gray:size=180x320:rate=30:d=1",
                    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "1", "-c:v", "libx264", "-c:a", "aac",
                    str(clip)], check=True)
    base = {"version": "0.1", "canvas": {"width": 180, "height": 320, "fps": 30}, "target_duration_ms": 1000,
            "sources": [{"id": "s", "path": str(clip), "duration_ms": 1000}],
            "tracks": {"video": [{"id": "c1", "source": "s", "in_ms": 0, "out_ms": 1000}]}}
    red_minus_blue = {}
    for preset in ("warm", "cool"):
        v = look_values(preset, 100, {"mean_luma": 0.5, "contrast": 0.2})
        tl = _with(base, look={"preset": preset, "strength": 100, "eq": v["eq"], "temperature_k": v["temperature_k"],
                               "denoise": True})
        out = tmp_path / f"{preset}.mp4"
        subprocess.run(build_command(to_render_model(tl), out, None, "ultrafast", 28), check=True)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out), "-frames:v", "1", "-f", "rawvideo",
                              "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        px = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(float)
        red_minus_blue[preset] = px[:, 0].mean() - px[:, 2].mean()
    assert red_minus_blue["warm"] > 5 and red_minus_blue["cool"] < -5


def test_nan_and_infinity_are_schema_errors() -> None:  # H-0048 F1
    tl = read_json(VALID[0])
    for bad in (float("nan"), float("inf"), float("-inf")):
        tl["look"]["eq"]["gamma"] = bad
        issues = validate(tl, base_dir=ROOT)
        assert issues and {(i.code, i.path) for i in issues} == {("E_SCHEMA", "/look/eq/gamma")}


def test_strength_zero_is_no_filter_at_all(tmp_path: Path) -> None:  # H-0048 F4
    from src.render import build_command
    from src.render.adapter import to_render_model

    for preset in LOOK_PRESETS:
        v = look_values(preset, 0, {"mean_luma": 0.2, "contrast": 0.05})
        assert v["denoise"] is False and v["eq"] == {"brightness": 0, "contrast": 1, "saturation": 1, "gamma": 1}
        tl = read_json(VALID[0])
        tl["look"] = {"preset": preset, "strength": 0, "eq": v["eq"], "denoise": v["denoise"],
                      **({"temperature_k": v["temperature_k"]} if "temperature_k" in v else {})}
        graph = " ".join(build_command(to_render_model(tl), tmp_path / "o.mp4", None, "veryfast", 20))
        assert "hqdn3d" not in graph and "eq=" not in graph and "lutyuv" not in graph


def test_auto_stats_weight_every_source_by_duration(monkeypatch: pytest.MonkeyPatch) -> None:  # H-0048 F3
    from app import tools
    from src.edit.ops import EditContext

    stats = {"a.mp4": {"mean_luma": 0.2, "contrast": 0.1, "bands": {"top": 0.0, "middle": 0.0, "bottom": 0.4}},
             "b.mp4": {"mean_luma": 0.8, "contrast": 0.3, "bands": {"top": 0.4, "middle": 0.0, "bottom": 0.0}}}
    monkeypatch.setattr(tools, "analyze", lambda p: stats[Path(p).name])
    tl = {"sources": [{"id": "a", "path": "a.mp4"}, {"id": "b", "path": "b.mp4"}],
          "tracks": {"video": [{"source": "a", "in_ms": 0, "out_ms": 1000},
                               {"source": "b", "in_ms": 0, "out_ms": 3000}]}}
    st = tools._stats(tl, EditContext(words=[], source_id="a", base_dir=ROOT))
    assert st["mean_luma"] == 0.65 and st["contrast"] == 0.25
    assert st["bands"] == {"top": 0.3, "middle": 0.0, "bottom": 0.1}
    tl["tracks"]["video"] = tl["tracks"]["video"][:1]  # one source: its own values, unchanged
    assert tools._stats(tl, EditContext(words=[], source_id="a", base_dir=ROOT)) == stats["a.mp4"]


def test_contrast_colors_dark_text_only_on_a_bright_band() -> None:  # H-0049 auto contrast
    from src.look import BRIGHT_BAND, contrast_colors

    assert contrast_colors(0.9)["text"] == "#111111" and contrast_colors(0.9)["outline"] == "#FFFFFF"
    assert contrast_colors(BRIGHT_BAND)["text"] == "#111111"
    assert contrast_colors(BRIGHT_BAND - 0.001)["text"] == "#FFFFFF" and contrast_colors(0.1)["outline"] == "#000000"
    for v in (0.0, 0.5, 1.0):
        tl = read_json(FIX / "valid" / "lv4_caption_top_auto.json")
        tl["caption_layout"]["contrast"] = contrast_colors(v)
        assert validate(tl, base_dir=ROOT) == []
