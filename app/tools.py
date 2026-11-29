"""Studio core ops (H-0047): every UI action is a pure op `fn(tl, ctx, **params) -> tl`, validated by the op.

All numbers (cut ranges, zoom times, durations) are computed here by code from ASR word times (I-4); no LLM.
`STUDIO_OPS[name]` = {"fn", "tool", "params", "explain"}; `explain(params, before, after)` -> {"key", "vars"}
is the one-line "what changed" note (the UI turns the key into EN or AR text).
"""
from __future__ import annotations

import copy
import json
from typing import Any

from src.edit import ops as edit_ops
from src.edit.ops import MIN_GAP_CUT_MS, PAD_MS, EditContext, OpError, present_words, total_ms, word_pieces
from src.presets import CAPTION_PRESETS
from src.recipes import FILLERS, RECIPES_DIR, RecipeError, _norm, compile_recipe, load_recipe

Timeline = dict[str, Any]
MAX_SHORT_MS = 60_000  # a Short is at most 60 s
ZOOM = {"low": (6000, 1.10), "medium": (4000, 1.15), "high": (2500, 1.20)}  # intensity -> (min spacing ms, scale)
ZOOM_MS = 800
ZOOM_MIN_AT_MS = 1000  # no punch-in during the first second (the hook frame stays wide)


def _s(ms: int) -> float:
    return round(ms / 1000, 1)


def removable_silence_ms(tl: Timeline, ctx: EditContext) -> int:
    """Silence set_duration may remove: every no-word gap minus PAD_MS next to speech, gaps < MIN_GAP_CUT_MS skipped."""
    total, bounds, pos = total_ms(tl), [], 0
    for _, s, e in word_pieces(tl, ctx):
        if s > pos:
            bounds.append((pos, s))
        pos = max(pos, e)
    if pos < total:
        bounds.append((pos, total))
    out = 0
    for a, b in bounds:
        ra = a if a == 0 else a + PAD_MS
        rb = b if b == total else b - PAD_MS
        if rb - ra >= MIN_GAP_CUT_MS:
            out += rb - ra
    return out


def auto_edit(tl: Timeline, ctx: EditContext) -> Timeline:
    """Cut filler words, then remove dead air, capped at MAX_SHORT_MS. Fails when there is nothing to cut."""
    out = tl
    fillers = [w["id"] for w, _, _ in present_words(out, ctx) if _norm(w["text"]) in FILLERS]
    if fillers:
        out = edit_ops.delete_words(out, ctx, fillers)
    total, fps = total_ms(out), out["canvas"]["fps"]
    target = min(MAX_SHORT_MS, total - removable_silence_ms(out, ctx))
    if (total - target) * fps > 1000 and target > 0:
        out = edit_ops.set_duration(out, ctx, target)
    if out is tl:
        raise OpError("E_OP_NOTHING", "no filler words or silence to cut")
    return out


def set_caption_style(tl: Timeline, ctx: EditContext, preset: str) -> Timeline:
    return edit_ops.set_caption_style(tl, ctx, preset)


def auto_zoom(tl: Timeline, ctx: EditContext, intensity: str = "medium") -> Timeline:
    """Replace all zooms with punch-ins at caption starts, at least `spacing` apart (ZOOM table)."""
    if intensity not in ZOOM:
        raise OpError("E_OP_PARAM", f"intensity must be one of {', '.join(ZOOM)}")
    spacing, scale = ZOOM[intensity]
    out = copy.deepcopy(tl)
    out["tracks"]["effects"] = [e for e in out["tracks"].get("effects", []) if e.get("type") != "zoom"]
    if not out["tracks"]["effects"]:
        del out["tracks"]["effects"]
    total = total_ms(out)
    starts = sorted(c["start_ms"] for c in out["tracks"].get("captions", []))
    if not starts:
        starts = list(range(spacing, total, spacing))
    last = -spacing
    for s in starts:
        if s >= ZOOM_MIN_AT_MS and s - last >= spacing and s + ZOOM_MS <= total:
            out = edit_ops.add_zoom(out, ctx, s, scale, ZOOM_MS)
            last = s
    if not any(e.get("type") == "zoom" for e in out["tracks"].get("effects", [])):
        raise OpError("E_OP_NOTHING", "the clip is too short for a zoom")
    return out


def recipe_ids() -> list[str]:
    """The ids of the readable recipes in recipes/ (the only values `apply_recipe` accepts; never a path)."""
    ids = set()
    for f in sorted(RECIPES_DIR.glob("*.json")):
        try:
            rid = json.loads(f.read_text(encoding="utf-8")).get("id")
        except (OSError, ValueError, AttributeError):
            continue
        if isinstance(rid, str) and not rid.endswith(".json"):
            ids.add(rid)
    return sorted(ids)


def apply_recipe(tl: Timeline, ctx: EditContext, recipe: str) -> Timeline:
    """Rebuild the edit from the source with one recipe (src.recipes); the current edit is replaced."""
    if recipe not in recipe_ids():
        raise OpError("E_OP_PARAM", "recipe must be a recipe id from recipes/")
    src = tl["sources"][0]
    try:
        r = load_recipe(recipe)
        res = compile_recipe(r, {}, list(ctx.words), {"kind": "video", "path": src["path"],
                             "duration_ms": src["duration_ms"], "has_audio": src.get("has_audio", True)},
                             allow_dev=ctx.allow_dev, base_dir=ctx.base_dir)
    except RecipeError as e:
        raise OpError(e.code, str(e)) from None
    except (OSError, ValueError) as e:  # a recipe file that is not valid JSON
        raise OpError("E_RECIPE_INVALID", f"a recipe file could not be read: {type(e).__name__}") from None
    return res["timeline"]


def _zooms(tl: Timeline) -> int:
    return sum(1 for e in tl["tracks"].get("effects", []) if e.get("type") == "zoom")


STUDIO_OPS: dict[str, dict[str, Any]] = {
    "auto_edit": {"fn": auto_edit, "tool": "edit", "params": {},
                  "explain": lambda p, a, b: {"key": "note.auto_edit", "vars": {
                      "seconds": _s(total_ms(b)), "removed_s": _s(total_ms(a) - total_ms(b))}}},
    "set_caption_style": {"fn": set_caption_style, "tool": "captions",
                          "params": {"preset": {"type": "enum", "enum": list(CAPTION_PRESETS), "default": "clean"}},
                          "explain": lambda p, a, b: {"key": "note.set_caption_style", "vars": {
                              "preset": p["preset"]}}},
    "auto_zoom": {"fn": auto_zoom, "tool": "zoom",
                  "params": {"intensity": {"type": "enum", "enum": list(ZOOM), "default": "medium"}},
                  "explain": lambda p, a, b: {"key": "note.auto_zoom", "vars": {
                      "count": _zooms(b), "intensity": p.get("intensity", "medium")}}},
    "apply_recipe": {"fn": apply_recipe, "tool": "remix", "params": {"recipe": {"type": "enum", "enum": recipe_ids}},
                     "explain": lambda p, a, b: {"key": "note.apply_recipe", "vars": {
                         "recipe": p["recipe"], "seconds": _s(total_ms(b))}}},
}


def check_params(name: str, params: dict[str, Any]) -> dict[str, Any]:
    """Unknown op or param, or an enum value outside its list -> OpError (E_OP_UNKNOWN / E_OP_PARAM)."""
    if name not in STUDIO_OPS:
        raise OpError("E_OP_UNKNOWN", f"unknown op {name!r}; known: {', '.join(STUDIO_OPS)}")
    spec = STUDIO_OPS[name]["params"]
    extra = set(params) - set(spec)
    if extra:
        raise OpError("E_OP_PARAM", f"unknown params for {name}: {', '.join(sorted(extra))}")
    out = {}
    for k, s in spec.items():
        v = params.get(k, s.get("default"))
        if v is None:
            raise OpError("E_OP_PARAM", f"{name} needs {k}")
        allowed = s["enum"]() if callable(s.get("enum")) else s.get("enum", [])
        if s["type"] == "enum" and (not isinstance(v, str) or v not in allowed):
            raise OpError("E_OP_PARAM", f"{k} must be one of {', '.join(allowed)}")
        if s["type"] == "string" and not isinstance(v, str):
            raise OpError("E_OP_PARAM", f"{k} must be a string")
        out[k] = v
    return out
