"""Caption editor (H-0050, ADR-0029 R3: the human fallback when ASR is wrong).

`edit_caption(caption_id, text, start_ms, end_ms)` is one undoable Studio op (History version + note). It touches only
that caption: new text (NFC, trimmed, single spaces), new timing, `dir` recomputed from the text (the renderer's rule,
src/bidi.first_strong_dir) and `human_verified: true`. Words, cuts, zooms and look are unchanged; nothing is
re-transcribed (the preview re-render is the normal cached FFmpeg render of the new timeline).

Timing is bounded by code (I-4), never trusted from the client:
- the caption must stay inside its free slot: [end of the previous caption (or 0), start of the next (or the
  timeline end)), so captions never overlap and never leave the clip (E_CAPTION_OVERLAP / E_CAPTION_BOUNDS);
- start/end are snapped to the nearest frame (ms = k*1000 // fps); a snapped value that would cross a slot edge is
  pinned to that edge (a neighbour's own edge may be off-grid when it came from ASR word times);
- at least one frame long after snapping (E_CAPTION_SHORT).
"""
from __future__ import annotations

import copy
import re
import unicodedata
from typing import Any

from app.tools import STUDIO_OPS
from src.bidi import first_strong_dir
from src.edit.ops import EditContext, OpError, total_ms

Timeline = dict[str, Any]
MAX_TEXT = 120  # characters; a Short caption is 1-2 lines
MAX_MS = 60_000
_BAD = re.compile(r"[{}\\\x00-\x08\x0b-\x1f\x7f]")  # ASS override braces/backslash and control characters


def snap(ms: int, fps: int) -> int:
    """Nearest frame start: k = round(ms * fps / 1000) in integers, ms = k*1000 // fps."""
    return (2 * ms * fps + 1000) // 2000 * 1000 // fps


def clean_text(text: str) -> str:
    t = " ".join(unicodedata.normalize("NFC", text).split())
    if not t:
        raise OpError("E_OP_PARAM", "caption text is empty")
    if len(t) > MAX_TEXT:
        raise OpError("E_OP_PARAM", f"caption text is longer than {MAX_TEXT} characters")
    if _BAD.search(t):
        raise OpError("E_OP_PARAM", "caption text may not contain { } \\ or control characters")
    return t


def slot(tl: Timeline, caption_id: str) -> tuple[int, int, int]:
    """(index, lo, hi): where caption `caption_id` may sit without touching its neighbours or leaving the timeline."""
    caps = tl["tracks"].get("captions", [])
    idx = next((i for i, c in enumerate(caps) if c["id"] == caption_id), None)
    if idx is None:
        raise OpError("E_OP_PARAM", f"no caption {caption_id!r}")
    key = (caps[idx]["start_ms"], idx)  # order by start, ties by position in the track
    lo = max((c["end_ms"] for i, c in enumerate(caps) if (c["start_ms"], i) < key), default=0)
    hi = min((c["start_ms"] for i, c in enumerate(caps) if (c["start_ms"], i) > key), default=total_ms(tl))
    return idx, lo, min(hi, total_ms(tl))


def edit_caption(tl: Timeline, ctx: EditContext, caption_id: str, text: str, start_ms: int, end_ms: int) -> Timeline:
    idx, lo, hi = slot(tl, caption_id)
    t = clean_text(text)
    if start_ms >= end_ms:
        raise OpError("E_CAPTION_SHORT", "the caption must end after it starts")
    if end_ms > total_ms(tl):
        raise OpError("E_CAPTION_BOUNDS", f"the caption must end by {total_ms(tl)} ms (the end of the video)")
    if start_ms < lo or end_ms > hi:
        raise OpError("E_CAPTION_OVERLAP", f"the caption must stay between {lo} and {hi} ms (its neighbours)")
    fps = tl["canvas"]["fps"]
    s, e = max(snap(start_ms, fps), lo), min(snap(end_ms, fps), hi)
    if e <= s:
        raise OpError("E_CAPTION_SHORT", "the caption must be at least one frame long")
    old = tl["tracks"]["captions"][idx]
    new = {**old, "text": t, "start_ms": s, "end_ms": e, "dir": first_strong_dir(t) or "ltr", "human_verified": True}
    if new == old:
        raise OpError("E_OP_NOTHING", "the caption is unchanged")
    out = copy.deepcopy(tl)
    out["tracks"]["captions"][idx] = new
    return out


def _note(p: dict[str, Any], a: Timeline, b: Timeline) -> dict[str, Any]:
    c = next(x for x in b["tracks"]["captions"] if x["id"] == p["caption_id"])
    return {"key": "note.edit_caption", "vars": {"text": c["text"], "start": round(c["start_ms"] / 1000, 2),
                                                 "end": round(c["end_ms"] / 1000, 2)}}


STUDIO_OPS["edit_caption"] = {
    "fn": edit_caption, "tool": "caption_edit", "explain": _note,
    "params": {"caption_id": {"type": "string"}, "text": {"type": "string"},
               "start_ms": {"type": "int", "min": 0, "max": MAX_MS},
               "end_ms": {"type": "int", "min": 0, "max": MAX_MS}},
}


def captions_view(tl: Timeline) -> dict[str, Any]:
    """The caption list for the editor UI, with each caption's free slot so the inputs can show their limits."""
    rows = []
    for c in tl["tracks"].get("captions", []):
        _, lo, hi = slot(tl, c["id"])
        rows.append({k: c[k] for k in ("id", "text", "start_ms", "end_ms", "dir")} |
                    {"human_verified": bool(c.get("human_verified")), "min_start_ms": lo, "max_end_ms": hi})
    return {"fps": tl["canvas"]["fps"], "duration_ms": total_ms(tl), "captions": rows}


def install(api: Any, st: Any) -> None:
    """GET /api/projects/{pid}/captions (the op itself goes through POST .../ops like every other op)."""

    @api.get("/api/projects/{pid}/captions")
    def captions(pid: str) -> dict[str, Any]:
        _, tl = st.hist(pid).head()
        return captions_view(tl)
