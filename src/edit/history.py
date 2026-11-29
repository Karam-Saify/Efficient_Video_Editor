"""Version store for edit sessions (H-0025 G4): `cache/<video_id>/edit/history/v<N>.json`, one timeline per file.

`save(tl)` writes the next version N (v0 is the first) and drops the redo stack; `undo()` moves the head vN to
`redo/vN.json` and returns vN-1, which is then the head again; `redo()` moves the newest undone version back and
returns it (H-0047). Files are written with sorted keys so the same edit gives byte-identical history files.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from src.edit.ops import OpError

_NAME = re.compile(r"^v(\d+)\.json$")


class History:
    def __init__(self, root: Path) -> None:
        self.root = root

    def versions(self) -> list[int]:
        if not self.root.is_dir():
            return []
        return sorted(int(m.group(1)) for p in self.root.iterdir() if (m := _NAME.match(p.name)))

    def path(self, n: int) -> Path:
        return self.root / f"v{n}.json"

    def _redo_dir(self) -> Path:
        return self.root / "redo"

    def redo_versions(self) -> list[int]:
        d = self._redo_dir()
        if not d.is_dir():
            return []
        return sorted(int(m.group(1)) for p in d.iterdir() if (m := _NAME.match(p.name)))

    def save(self, tl: dict[str, Any]) -> int:
        for n in self.redo_versions():
            (self._redo_dir() / f"v{n}.json").unlink()
        vs = self.versions()
        n = vs[-1] + 1 if vs else 0
        self.root.mkdir(parents=True, exist_ok=True)
        self.path(n).write_text(json.dumps(tl, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return n

    def load(self, n: int) -> dict[str, Any]:
        return json.loads(self.path(n).read_text(encoding="utf-8"))

    def head(self) -> tuple[int, dict[str, Any]]:
        vs = self.versions()
        if not vs:
            raise OpError("E_OP_UNDO", f"no versions in {self.root}")
        return vs[-1], self.load(vs[-1])

    def undo(self) -> dict[str, Any]:
        vs = self.versions()
        if len(vs) < 2:
            raise OpError("E_OP_UNDO", "nothing to undo (only v0 or no version)")
        self._redo_dir().mkdir(parents=True, exist_ok=True)
        self.path(vs[-1]).replace(self._redo_dir() / f"v{vs[-1]}.json")
        return self.load(vs[-2])

    def redo(self) -> dict[str, Any]:
        rs = self.redo_versions()
        if not rs:
            raise OpError("E_OP_REDO", "nothing to redo")
        (self._redo_dir() / f"v{rs[0]}.json").replace(self.path(rs[0]))
        return self.load(rs[0])

    def clear(self) -> None:
        for n in self.versions():
            self.path(n).unlink()
        for n in self.redo_versions():
            (self._redo_dir() / f"v{n}.json").unlink()
