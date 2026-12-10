"""Text normalisation applied to reference AND hypothesis before WER/CER (H-0051, ADR-0030 R1).

Rules, in order (each has a unit test in tests/test_bench_asr.py):
1. Unicode NFC.
2. Invisible format characters removed (Unicode category Cf: RLM/LRM, bidi isolates/embeddings, ZWJ/ZWNJ):
   direction marks are layout, not words; a caption with marks must score like the same caption without.
3. Alef forms  أ U+0623, إ U+0625, آ U+0622, ٱ U+0671  ->  ا U+0627.
4. Alef maqsura  ى U+0649  ->  ي U+064A.
5. Ta marbuta  ة U+0629  ->  ه U+0647.
6. Diacritics removed: U+064B..U+0652 (tanwin, harakat, shadda, sukun) and U+0670 (superscript alef).
7. Tatweel U+0640 removed.
8. Punctuation (every Unicode category P*, which includes ، ؛ ؟ and Latin punctuation, apostrophes) -> space.
9. Latin lowercased (str.lower on the whole string; Arabic has no case).
10. Whitespace runs collapsed to one space, trimmed.

Digits (Western and Arabic-Indic) are kept: Arabizi uses 2/3/5/7 as letters. Symbols (category S*) are kept.
This normaliser is for SCORING only; the pipeline never normalises Arabic text (CONVENTIONS.md).
"""
from __future__ import annotations

import re
import unicodedata

ALEF_FORMS = {"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا"}
MAP = str.maketrans({**ALEF_FORMS, "ى": "ي", "ة": "ه"})
DIACRITICS = frozenset([*map(chr, range(0x064B, 0x0653)), "ٰ"])
TATWEEL = "ـ"
_WS = re.compile(r"\s+")


def normalize(text: str) -> str:
    out = []
    for ch in unicodedata.normalize("NFC", text).translate(MAP):
        cat = unicodedata.category(ch)
        if cat == "Cf" or ch in DIACRITICS or ch == TATWEEL:
            continue
        out.append(" " if cat.startswith("P") else ch)
    return _WS.sub(" ", "".join(out).lower()).strip()
