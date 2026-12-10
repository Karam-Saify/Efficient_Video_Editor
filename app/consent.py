"""Upload consent (H-0050): the uploader confirms they own or may use the footage; the server keeps the record.

The UI shows STATEMENT[ui]; the upload form sends `consent=true`. Anything else -> 400 E_CONSENT before a byte of
the video is stored. The record (both statements, the language shown, a UTC timestamp, a version) is written to
project.json["consent"] and appended to `<studio_data>/consent.jsonl` (an audit trail that a re-upload keeps).
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

VERSION = 1
STATEMENT = {"en": "I own or have permission to use this footage.",
             "ar": "أملك هذا الفيديو أو لدي إذن باستخدامه."}


def accepted(value: str) -> bool:
    return value.strip().lower() == "true"


def record(ui: str, filename: str, now: float | None = None) -> dict[str, Any]:
    t = time.gmtime(time.time() if now is None else now)
    return {"given": True, "version": VERSION, "shown_language": ui, "statement": dict(STATEMENT),
            "filename": Path(filename).name, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", t)}


def log(root: Path, pid: str, rec: dict[str, Any]) -> None:
    root.mkdir(parents=True, exist_ok=True)
    with (root / "consent.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps({"project": pid, **rec}, ensure_ascii=False) + "\n")
