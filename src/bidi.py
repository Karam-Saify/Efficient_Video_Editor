"""Text direction from Unicode bidi classes (stdlib `unicodedata`; code decides, never the LLM).

strong_counts: number of strong left-to-right (L) and right-to-left (R, AL) characters.
text_dir:      "rtl" when R+AL strong characters outnumber L ones, else "ltr" (H-0024 G3 caption rule).
majority_dir:  the caption base direction (ADR-0027 item 6, H-0058) = text_dir; the renderer forces it with
               LRM/RLM marks (src/render/fontrun.tag_lines). Marks themselves are not counted.
first_strong_dir: direction of the first strong character, or None; this is what libass's auto base
               direction (ASS `Encoding: -1`, FriBidi P2/P3) picks, i.e. what the renderer will lay out.
"""
from __future__ import annotations

import unicodedata

RTL_CLASSES = frozenset({"R", "AL"})
LRM, RLM = "\u200e", "\u200f"
MARKS = frozenset({LRM, RLM, "\u061c"})  # format controls: steer bidi, are not script


def strong_counts(text: str) -> tuple[int, int]:
    """(ltr, rtl) strong character counts."""
    ltr = rtl = 0
    for ch in text:
        if ch in MARKS:
            continue
        c = unicodedata.bidirectional(ch)
        if c == "L":
            ltr += 1
        elif c in RTL_CLASSES:
            rtl += 1
    return ltr, rtl


def text_dir(text: str) -> str:
    ltr, rtl = strong_counts(text)
    return "rtl" if rtl > ltr else "ltr"


def majority_dir(text: str) -> str:
    """Majority-script base direction (strong characters, ties and no-strong -> "ltr")."""
    return text_dir(text)


def first_strong_dir(text: str) -> str | None:
    for ch in text:
        c = unicodedata.bidirectional(ch)
        if c == "L":
            return "ltr"
        if c in RTL_CLASSES:
            return "rtl"
    return None
