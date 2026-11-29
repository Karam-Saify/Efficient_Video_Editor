"""Source frame analysis for Studio Step 2 (H-0048): the "Enhance lighting" look and caption band choice.

All numbers here are computed by code from a few decoded frames (I-3: no frame ever goes to an LLM; I-4: no LLM
arithmetic). One decode pass per source gives both:
  * `mean_luma` and `contrast` (mean and standard deviation of luma, 0..1) -> `look_values()` picks FFmpeg `eq`
    values for a preset and a strength;
  * `bands` = burned-in text score per caption band (top / middle / bottom) -> `pick_band()`.

The text score is the density of *static* edges in the band: Canny edges that are present in at least
STATIC_SHARE of the sampled frames. Burned-in text (price tags, watermarks, subtitles) stays put while the footage
moves, so it is static; moving content is not. Bands are measured on the centre 9:16 crop the renderer shows.
Results are cached in `cache/<video_id>/analysis/frames_v<ANALYSIS_VERSION>.json` (video_id = content hash), so a
source is decoded once. Same file -> same frames (fixed frame indices) -> same numbers.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from src.common import cache_dir, read_json, video_id, write_json

ANALYSIS_VERSION = 2  # v2 (H-0049): + band_luma
BRIGHT_BAND = 0.62  # band mean luma at or above this gets dark text (contrast_colors)
N_FRAMES = 8
WORK_W = 270  # analysis width (px); frames are downscaled before any maths
STATIC_SHARE = 0.75
# Caption bands as fractions of the 9:16 canvas height, where each position's text box lands (src/render).
BANDS: dict[str, tuple[float, float]] = {"top": (0.10, 0.28), "middle": (0.40, 0.60), "bottom": (0.68, 0.86)}
BAND_PREFERENCE = ("bottom", "top", "middle")  # tie order: bottom is the Shorts norm, middle covers faces last
BAND_TIE = 0.01  # a band must be this much cleaner to beat a preferred one
LOOK_PRESETS = ("auto", "brighter", "warm", "cool")
NEUTRAL_K = 6500
TARGET_LUMA, TARGET_CONTRAST = 0.48, 0.20


def _crop_9x16(w: int, h: int) -> tuple[int, int, int, int]:
    """x, y, cw, ch of the centre 9:16 crop (what render's crop_center keeps)."""
    if w * 16 > h * 9:
        cw = h * 9 // 16
        return (w - cw) // 2, 0, cw, h
    ch = w * 16 // 9
    return 0, (h - ch) // 2, w, ch


def measure(path: Path) -> dict[str, Any]:
    """Decode N_FRAMES evenly spaced frames and compute luma stats and band text scores (uncached)."""
    import cv2
    import numpy as np

    cap = cv2.VideoCapture(str(path))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    idx = sorted({min(n - 1, round((i + 0.5) * n / N_FRAMES)) for i in range(N_FRAMES)})
    grays = []
    for i in idx:
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, frame = cap.read()
        if not ok:
            continue
        h, w = frame.shape[:2]
        x, y, cw, ch = _crop_9x16(w, h)
        g = cv2.cvtColor(frame[y:y + ch, x:x + cw], cv2.COLOR_BGR2GRAY)
        grays.append(cv2.resize(g, (WORK_W, round(WORK_W * 16 / 9)), interpolation=cv2.INTER_AREA))
    cap.release()
    if not grays:
        raise ValueError(f"no frame could be decoded from {path.name}")
    stack = np.stack(grays).astype(np.float64) / 255.0
    edges = np.stack([cv2.Canny(g, 100, 200) > 0 for g in grays])
    static = edges.mean(axis=0) >= STATIC_SHARE if len(grays) > 1 else edges[0]
    hh = static.shape[0]
    bands = {b: round(float(static[round(a * hh):round(z * hh)].mean()), 4) for b, (a, z) in BANDS.items()}
    sh = stack.shape[1]
    band_luma = {b: round(float(stack[:, round(a * sh):round(z * sh)].mean()), 4) for b, (a, z) in BANDS.items()}
    return {"version": ANALYSIS_VERSION, "frames": [int(i) for i in idx][:len(grays)],
            "mean_luma": round(float(stack.mean()), 4), "contrast": round(float(stack.std()), 4), "bands": bands,
            "band_luma": band_luma}


def contrast_colors(band_luma: float) -> dict[str, Any]:
    """Auto contrast (H-0049, ADR-0029): caption colours from the mean luma under the caption band. A bright band
    (sky, white wall) gets near-black text on a white edge; anything else white text on a black edge. Code decides."""
    v = round(float(band_luma), 4)
    if v >= BRIGHT_BAND:
        return {"band_luma": v, "text": "#111111", "outline": "#FFFFFF", "highlight": "#D00000"}
    return {"band_luma": v, "text": "#FFFFFF", "outline": "#000000", "highlight": "#FFD400"}


def analyze(path: Path) -> dict[str, Any]:
    """`measure(path)`, cached per source content hash."""
    p = cache_dir(video_id(path)) / "analysis" / f"frames_v{ANALYSIS_VERSION}.json"
    if p.is_file():
        return read_json(p)
    res = measure(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    write_json(p, res)
    return res


def pick_band(bands: dict[str, float]) -> str:
    """The band with the least burned-in text; a preferred band wins unless another is BAND_TIE cleaner."""
    best = BAND_PREFERENCE[0]
    for b in BAND_PREFERENCE[1:]:
        if bands[b] < bands[best] - BAND_TIE:
            best = b
    return best


def _clamp(v: float, lo: float, hi: float) -> float:
    return round(min(hi, max(lo, v)), 3)


def look_values(preset: str, strength: int, stats: dict[str, Any]) -> dict[str, Any]:
    """FFmpeg eq values (+ colour temperature) for a preset at strength 0..100, and why (a reason code).

    Auto corrects toward TARGET_LUMA / TARGET_CONTRAST from the measured stats; Brighter lifts mid-tones (gamma)
    regardless; Warm / Cool are a light Auto plus a colour temperature shift. Strength scales every delta, so 0 is
    neutral. Ranges stay inside the schema bounds (schemas/timeline.schema.json `look`)."""
    if preset not in LOOK_PRESETS:
        raise ValueError(f"preset must be one of {', '.join(LOOK_PRESETS)}")
    s = max(0, min(100, int(strength))) / 100
    luma, con = float(stats["mean_luma"]), float(stats["contrast"])
    dark, flat = max(0.0, TARGET_LUMA - luma), max(0.0, TARGET_CONTRAST - con)
    bright = max(0.0, luma - 0.62)
    auto_w = 1.0 if preset == "auto" else 0.5
    # a small base lift (visible polish even on well-lit footage) plus a correction proportional to the error
    gamma = 1 + auto_w * s * (0.05 + min(0.35, dark * 2.0)) if bright == 0 else 1.0
    brightness = auto_w * s * (min(0.08, dark * 0.3) - min(0.06, bright * 0.4))
    contrast = 1 + auto_w * s * (0.04 + min(0.25, flat * 1.5))
    saturation = 1 + s * 0.12
    if preset == "brighter":
        gamma, brightness, contrast = 1 + s * 0.30 + s * min(0.15, dark), s * 0.04, 1 + s * 0.05
    out: dict[str, Any] = {"eq": {"brightness": _clamp(brightness, -0.2, 0.2), "contrast": _clamp(contrast, 0.8, 1.4),
                                  "saturation": _clamp(saturation, 0.8, 1.4), "gamma": _clamp(gamma, 0.8, 1.5)},
                           "denoise": s > 0}  # H-0048 F4: strength 0 = no filter at all
    if preset == "warm":
        out["temperature_k"] = round(NEUTRAL_K - 2000 * s)
    elif preset == "cool":
        out["temperature_k"] = round(NEUTRAL_K + 2500 * s)
    why = "dark" if dark >= 0.05 else "flat" if flat >= 0.04 else "bright" if bright > 0 else "ok"
    if preset != "auto":
        why = preset
    return {**out, "why": why}
