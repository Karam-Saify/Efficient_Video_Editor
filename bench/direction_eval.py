"""Caption reading-order KPI: % of mixed-script caption lines whose visual order is correct (H-0051, ADR-0030 R6).

Definition (the code below IS the definition):
- A line is MIXED when it has at least one strong LTR character (bidi class L, e.g. Latin) and at least one strong
  RTL character (R or AL, e.g. Arabic). Pure-Arabic and pure-Arabizi (Latin-only) lines are excluded: one script
  cannot come out in the wrong order. Lines using explicit embeddings/overrides (LRE RLE LRO RLO PDF) are counted
  as "unsupported" and excluded (our pipeline never emits them).
- EXPECTED order: the Unicode Bidi Algorithm (UBA) applied to the line with every invisible format character
  removed, at the MAJORITY-SCRIPT base direction: RTL when strong R+AL characters outnumber strong L ones, else LTR
  (ties -> LTR; same rule as `src.bidi.text_dir`, the H-0024 caption rule). A reader of a mostly-Arabic line reads
  it right to left; of a mostly-Latin line left to right.
- RENDERED order: the UBA applied to the line exactly as stored (marks and isolates included), at the base
  direction the renderer picks: the first strong character outside isolates (UBA P2/P3, what libass picks with
  ASS `Encoding: -1`, E6); no strong character -> LTR.
- The line is CORRECT when the visible characters come out in the same left-to-right sequence in both.
- KPI = correct mixed lines / mixed lines x 100. No mixed lines -> None ("not measured").

UBA subset implemented (stdlib `unicodedata` only): isolates (LRI RLI FSI PDI) as nested runs with the initiator and
PDI acting as neutrals outside, W1-W7, N1-N2, I1-I2, L1 (trailing whitespace to paragraph level), L2 (reordering).
Not implemented: explicit embeddings/overrides (rejected, see above), N0 bracket pairs, L3/L4 (combining marks and
mirroring do not change which characters come first). Because N0 is skipped, a line whose only difference is a
bracket pair between scripts may be judged by N1/N2 alone; documented, not hidden.
"""
from __future__ import annotations

import argparse
import json
import unicodedata
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

ISOLATE_OPEN = {"LRI", "RLI", "FSI"}
EMBEDDINGS = {"LRE", "RLE", "LRO", "RLO", "PDF"}
NEUTRAL = {"B", "S", "WS", "ON", "LRI", "RLI", "FSI", "PDI"}
STRONG_R = {"R", "AL"}


class Unsupported(ValueError):
    pass


def _cls(ch: str) -> str:
    return unicodedata.bidirectional(ch) or "ON"


def _matching_pdi(types: Sequence[str], i: int) -> int:
    depth = 0
    for j in range(i + 1, len(types)):
        if types[j] in ISOLATE_OPEN:
            depth += 1
        elif types[j] == "PDI":
            if depth == 0:
                return j
            depth -= 1
    return len(types)  # unmatched initiator: isolate runs to the end


def _first_strong(types: Sequence[str]) -> str | None:
    """UBA P2/P3: first L/R/AL, skipping characters between an isolate initiator and its matching PDI."""
    i = 0
    while i < len(types):
        t = types[i]
        if t in ISOLATE_OPEN:
            i = _matching_pdi(types, i) + 1
            continue
        if t == "L":
            return "ltr"
        if t in STRONG_R:
            return "rtl"
        i += 1
    return None


def rendered_base(text: str) -> str:
    return _first_strong([_cls(c) for c in text]) or "ltr"


def strong_counts(text: str) -> tuple[int, int]:
    types = [_cls(c) for c in text]
    return sum(t == "L" for t in types), sum(t in STRONG_R for t in types)


def majority_base(text: str) -> str:
    ltr, rtl = strong_counts(text)
    return "rtl" if rtl > ltr else "ltr"


def is_mixed(text: str) -> bool:
    ltr, rtl = strong_counts(text)
    return ltr > 0 and rtl > 0


def _resolve(types: list[str], idx: list[int], level: int, levels: list[int]) -> None:
    """Resolve one isolating run sequence (positions `idx` of `types`) at embedding `level`; recurse into isolates."""
    seq: list[int] = []  # positions that belong to this run sequence
    k = 0
    while k < len(idx):
        p = idx[k]
        t = types[p]
        if t in ISOLATE_OPEN:
            end = k + 1
            depth = 0
            while end < len(idx):  # matching PDI inside this sequence
                tt = types[idx[end]]
                if tt in ISOLATE_OPEN:
                    depth += 1
                elif tt == "PDI":
                    if depth == 0:
                        break
                    depth -= 1
                end += 1
            inner = idx[k + 1:end]
            if t == "FSI":
                t = "RLI" if _first_strong([types[q] for q in inner]) == "rtl" else "LRI"
            inner_level = level + 1 + ((level + 1) % 2 == (0 if t == "RLI" else 1))
            _resolve(types, inner, inner_level, levels)
            seq.append(p)
            if end < len(idx):
                seq.append(idx[end])
            k = end + 1
            continue
        seq.append(p)
        k += 1

    seq = [p for p in seq if types[p] != "BN"]  # X9: BN removed; levelled below
    e = "R" if level % 2 else "L"
    rt = [types[p] for p in seq]
    n = len(rt)
    # W1
    for i in range(n):
        if rt[i] == "NSM":
            rt[i] = e if i == 0 else ("ON" if rt[i - 1] in ISOLATE_OPEN | {"PDI"} else rt[i - 1])
    # W2 + W3
    last = e
    for i in range(n):
        if rt[i] in {"L", "R", "AL"}:
            last = rt[i]
        elif rt[i] == "EN" and last == "AL":
            rt[i] = "AN"
    rt = ["R" if t == "AL" else t for t in rt]
    # W4
    for i in range(1, n - 1):
        if rt[i] == "ES" and rt[i - 1] == rt[i + 1] == "EN":
            rt[i] = "EN"
        elif rt[i] == "CS" and rt[i - 1] == rt[i + 1] and rt[i - 1] in {"EN", "AN"}:
            rt[i] = rt[i - 1]
    # W5
    i = 0
    while i < n:
        if rt[i] == "ET":
            j = i
            while j < n and rt[j] == "ET":
                j += 1
            if (i > 0 and rt[i - 1] == "EN") or (j < n and rt[j] == "EN"):
                rt[i:j] = ["EN"] * (j - i)
            i = j
        else:
            i += 1
    # W6
    rt = ["ON" if t in {"ES", "ET", "CS"} else t for t in rt]
    # W7
    last = e
    for i in range(n):
        if rt[i] in {"L", "R"}:
            last = rt[i]
        elif rt[i] == "EN" and last == "L":
            rt[i] = "L"
    # N1 / N2
    i = 0
    while i < n:
        if rt[i] in NEUTRAL:
            j = i
            while j < n and rt[j] in NEUTRAL:
                j += 1
            before = e if i == 0 else ("L" if rt[i - 1] == "L" else "R")
            after = e if j == n else ("L" if rt[j] == "L" else "R")
            rt[i:j] = [before if before == after else e] * (j - i)
            i = j
        else:
            i += 1
    # I1 / I2
    for p, t in zip(seq, rt, strict=True):
        if level % 2 == 0:
            levels[p] = level + (1 if t == "R" else 2 if t in {"AN", "EN"} else 0)
        else:
            levels[p] = level + (1 if t in {"L", "EN", "AN"} else 0)


def levels_for(text: str, base: str) -> list[int]:
    types = [_cls(c) for c in text]
    if any(t in EMBEDDINGS for t in types):
        raise Unsupported("explicit embeddings/overrides are not supported")
    para = 1 if base == "rtl" else 0
    levels = [para] * len(types)
    _resolve(types, list(range(len(types))), para, levels)
    # X9 BN: take the previous character's level
    for i, t in enumerate(types):
        if t == "BN":
            levels[i] = levels[i - 1] if i else para
    # L1: trailing whitespace / isolate formatters, and whitespace before S/B, go to paragraph level
    i = len(types) - 1
    while i >= 0 and types[i] in {"WS", "BN", "LRI", "RLI", "FSI", "PDI"}:
        levels[i] = para
        i -= 1
    return levels


def visual_order(text: str, base: str) -> str:
    """Visible characters of `text` in left-to-right display order (format characters dropped)."""
    levels = levels_for(text, base)
    order = list(range(len(text)))
    if levels:
        lowest_odd = min(lv for lv in levels if lv % 2) if any(lv % 2 for lv in levels) else max(levels) + 1
        for lv in range(max(levels), lowest_odd - 1, -1):
            i = 0
            while i < len(order):
                if levels[order[i]] >= lv:
                    j = i
                    while j < len(order) and levels[order[j]] >= lv:
                        j += 1
                    order[i:j] = order[i:j][::-1]
                    i = j
                else:
                    i += 1
    return "".join(text[i] for i in order if unicodedata.category(text[i]) != "Cf")


def _visible(text: str) -> str:
    return "".join(c for c in text if unicodedata.category(c) != "Cf")


def line_correct(text: str) -> bool:
    content = _visible(text)
    return visual_order(text, rendered_base(text)) == visual_order(content, majority_base(content))


def evaluate_lines(lines: Iterable[str]) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for ln in lines:
        row: dict[str, Any] = {"line": ln}
        try:
            row["mixed"] = is_mixed(_visible(ln)) and not any(_cls(c) in EMBEDDINGS for c in ln)
            if any(_cls(c) in EMBEDDINGS for c in ln):
                raise Unsupported("embedding")
            row["correct"] = line_correct(ln)
            row["status"] = "ok"
        except Unsupported:
            row.update(mixed=False, correct=None, status="unsupported")
        rows.append(row)
    mixed = [r for r in rows if r["mixed"]]
    good = sum(1 for r in mixed if r["correct"])
    return {"lines_total": len(rows), "lines_mixed": len(mixed), "lines_correct": good,
            "lines_unsupported": sum(r["status"] == "unsupported" for r in rows),
            "pct_correct": 100 * good / len(mixed) if mixed else None, "rows": rows}


def build_parser() -> argparse.ArgumentParser:
    from bench import compute
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lines_file", type=Path, help="UTF-8 text, one caption line per line")
    compute.add_compute_args(ap)  # recorded only: no model
    return ap


def main(argv: Sequence[str] | None = None) -> None:
    from bench import compute
    a = compute.resolve(build_parser().parse_args(argv))
    r = evaluate_lines(ln for ln in a.lines_file.read_text(encoding="utf-8").splitlines() if ln.strip())
    print(json.dumps({k: v for k, v in r.items() if k != "rows"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
