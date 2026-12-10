"""Timeline v0 (integer ms, ARCHITECTURE.md) -> the renderer's internal model (seconds, pre-H-0004 shape).

Input adapter only: the FFmpeg graph and ASS writer are unchanged (H-0004 keeps rendering out of scope).
Fields the renderer does not implement are rejected by the validator (UNSUPPORTED_FIELD, src/capabilities.py,
docs/CAPABILITIES.md; H-0024), so they never reach this adapter: clip `crop` other than centre,
`audio`, a caption `style` that is not a preset, a zoom `scale` outside the rendered range.
H-0025: caption `style` (preset name, default clean) and zoom effects (`at`, `duration`, `scale` in seconds /
factor) are passed on. H-0058: caption `dir` is passed on; the ASS writer forces it with an LRM/RLM mark on any
line whose first strong character disagrees (ASS Encoding -1 = first strong; ADR-0027 item 6).
ms -> s conversion is code, never LLM (I-4).
Source `has_audio` (optional, default true; H-0009) is passed through: false makes the FFmpeg graph use
silence (anullsrc) for that source's clips instead of `[i:a]`, so silent sources render.
"""
from __future__ import annotations

from typing import Any

from src.presets import DEFAULT_PRESET, ZOOM_DEFAULT_SCALE


def to_render_model(tl: dict[str, Any]) -> dict[str, Any]:
    c = tl["canvas"]
    model: dict[str, Any] = {
        "output": {"width": c["width"], "height": c["height"], "fps": c["fps"], "reframe": "crop_center"},
        "sources": {s["id"]: {"path": s["path"], "duration": s["duration_ms"] / 1000,
                              "has_audio": s.get("has_audio", True)} for s in tl["sources"]},
        "clips": [{"id": v["id"], "source": v["source"], "in": v["in_ms"] / 1000, "out": v["out_ms"] / 1000}
                  for v in tl["tracks"]["video"]],
    }
    caps = tl["tracks"].get("captions", [])
    if caps:
        model["captions"] = {"items": [{"text": t["text"], "start_ms": t["start_ms"], "end_ms": t["end_ms"],
                                        "start": t["start_ms"] / 1000, "end": t["end_ms"] / 1000,
                                        "style": t.get("style", DEFAULT_PRESET), "dir": t["dir"],
                                        **({"words": [dict(w) for w in t["words"]]} if t.get("words") else {})}
                                       for t in caps]}
        model["captions"]["animation"] = tl.get("caption_animation", {}).get("type", "none")
    effects = tl["tracks"].get("effects", [])
    if effects:
        model["zooms"] = [{"at": e["at_ms"] / 1000, "end": (e["at_ms"] + e["duration_ms"]) / 1000,
                           "scale": e.get("scale", ZOOM_DEFAULT_SCALE)} for e in effects if e["type"] == "zoom"]
    if "look" in tl:  # H-0048: eq values were computed by src/look.py; the renderer only formats them
        lk = tl["look"]
        model["look"] = {"eq": dict(lk["eq"]), "temperature_k": lk.get("temperature_k"),
                         "denoise": lk.get("denoise", False)}
    if "caption_layout" in tl:
        model["caption_position"] = tl["caption_layout"]["position"]
        if "contrast" in tl["caption_layout"]:  # H-0049 auto contrast: colours picked by code from band luma
            model["caption_contrast"] = dict(tl["caption_layout"]["contrast"])
    return model
