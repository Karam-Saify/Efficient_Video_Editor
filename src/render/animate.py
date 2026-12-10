"""Caption animations as ASS override tags (H-0049). One libass path for preview and export; all times are integer
ms computed here by code (I-4).

  none      the event as is
  pop       {\\fscx85\\fscy85\\t(0,80,\\fscx104\\fscy104)\\t(80,160,\\fscx100\\fscy100)}: a 160 ms settle, not a bounce
  fade      {\\fad(120,80)}
  slide_up  {\\move(x,y+40,x,y,0,180)\\fad(180,0)}; x, y = the anchor libass would use for the alignment
  karaoke   one event per word, the whole line each time with the current word recoloured ({\\1c}) from the word's
            start to the next word's start. Tags sit only between words (at spaces / line breaks), never inside one,
            so Arabic letters keep joining, and the line is the same string in every event, so FriBidi gives the same
            right-to-left order and the text never moves. Word times come from `words`; without them the caption is
            split by character count.
"""
from __future__ import annotations

import re
from typing import Any

ANIMATIONS = ("none", "pop", "karaoke", "fade", "slide_up")
POP = "{\\fscx85\\fscy85\\t(0,80,\\fscx104\\fscy104)\\t(80,160,\\fscx100\\fscy100)}"
FADE = "{\\fad(120,80)}"
SLIDE_PX, SLIDE_MS = 40, 180


def ass_bgr(hex_rgb: str) -> str:
    return f"&H{hex_rgb[5:7]}{hex_rgb[3:5]}{hex_rgb[1:3]}&".upper()


def anchor(alignment: int, margin_v: int, w: int, h: int) -> tuple[int, int]:
    """(x, y) of the \\pos anchor for a centred ASS numpad alignment: 2 bottom, 5 middle, 8 top."""
    y = {2: h - margin_v, 5: h // 2, 8: margin_v}[alignment]
    return w // 2, y


def tokens(tagged: str) -> list[tuple[str, str]]:
    """ASS text -> [(kind, s)]: kind "word" (letters and any {...} tags inside it) or "sep" (a space or \\N)."""
    out: list[tuple[str, str]] = []
    cur, i = "", 0
    while i < len(tagged):
        if tagged[i] == "{":
            j = tagged.index("}", i) + 1
            cur, i = cur + tagged[i:j], j
            continue
        sep = " " if tagged[i] == " " else "\\N" if tagged.startswith("\\N", i) else None
        if sep:
            if cur:
                out.append(("word", cur))
            out.append(("sep", sep))
            cur, i = "", i + len(sep)
            continue
        cur, i = cur + tagged[i], i + 1
    if cur:
        out.append(("word", cur))
    return out


def word_bounds(item: dict[str, Any], texts: list[str]) -> list[int]:
    """len(texts) + 1 integer ms boundaries: word k is highlighted over [b[k], b[k+1]). Uses the caption's `words`
    when they match the line word for word, else splits the caption by character count."""
    s, e, n = item["start_ms"], item["end_ms"], len(texts)
    ws = item.get("words") or []
    if len(ws) == n:
        b = [s] + [min(e, max(s, w["start_ms"])) for w in ws[1:]] + [e]
    else:
        lens = [max(1, len(t)) for t in texts]
        tot, acc, b = sum(lens), 0, [s]
        for ln in lens[:-1]:
            acc += ln
            b.append(s + (e - s) * acc // tot)
        b.append(e)
    for k in range(1, len(b)):
        b[k] = max(b[k], b[k - 1])
    return b


def karaoke_events(item: dict[str, Any], tagged: str, primary: str, highlight: str) -> list[tuple[int, int, str]]:
    """[(start_ms, end_ms, text)] for one caption; zero-length events are dropped."""
    toks = tokens(tagged)
    widx = [i for i, (k, _) in enumerate(toks) if k == "word"]
    if not widx:
        return [(item["start_ms"], item["end_ms"], tagged)]
    b = word_bounds(item, [re.sub(r"\{[^}]*\}", "", toks[i][1]) for i in widx])
    on, off = "{\\1c" + ass_bgr(highlight) + "}", "{\\1c" + ass_bgr(primary) + "}"
    out = []
    for k, ti in enumerate(widx):
        if b[k + 1] > b[k]:
            out.append((b[k], b[k + 1], "".join(on + t + off if i == ti else t for i, (_, t) in enumerate(toks))))
    return out


def prefix(kind: str, alignment: int, margin_v: int, w: int, h: int) -> str:
    if kind == "pop":
        return POP
    if kind == "fade":
        return FADE
    if kind == "slide_up":
        x, y = anchor(alignment, margin_v, w, h)
        return f"{{\\move({x},{y + SLIDE_PX},{x},{y},0,{SLIDE_MS})\\fad({SLIDE_MS},0)}}"
    return ""
