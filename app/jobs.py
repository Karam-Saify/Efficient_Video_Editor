"""Background jobs (H-0047): one CPU worker thread, FIFO; clients poll `GET /api/jobs/{id}`.

A job is `fn(progress) -> result`, where `progress(fraction)` reports 0..1. Errors are stored as
`{"code", "message"}` (never a traceback in the API). Ids are `j1, j2, ...` in submit order.
"""
from __future__ import annotations

import itertools
import queue
import threading
import time
from collections.abc import Callable
from typing import Any

JobFn = Callable[[Callable[[float], None]], Any]


class Jobs:
    def __init__(self) -> None:
        self._jobs: dict[str, dict[str, Any]] = {}
        self._q: queue.Queue[tuple[str, JobFn]] = queue.Queue()
        self._ids = itertools.count(1)
        self._lock = threading.Lock()
        self._worker = threading.Thread(target=self._run, name="studio-cpu", daemon=True)
        self._worker.start()

    def submit(self, kind: str, fn: JobFn, message_key: str = "") -> str:
        with self._lock:
            jid = f"j{next(self._ids)}"
            self._jobs[jid] = {"id": jid, "kind": kind, "status": "queued", "progress": 0.0,
                               "message_key": message_key or f"job.{kind}", "result": None, "error": None,
                               "wall_s": None}
        self._q.put((jid, fn))
        return jid

    def get(self, jid: str) -> dict[str, Any] | None:
        with self._lock:
            j = self._jobs.get(jid)
            return dict(j) if j else None

    def _set(self, jid: str, **kw: Any) -> None:
        with self._lock:
            self._jobs[jid].update(kw)

    def _run(self) -> None:
        while True:
            jid, fn = self._q.get()
            t0 = time.monotonic()
            self._set(jid, status="running")

            def progress(f: float, jid: str = jid) -> None:
                self._set(jid, progress=round(max(0.0, min(1.0, float(f))), 3))

            try:
                result = fn(progress)
                self._set(jid, status="done", progress=1.0, result=result, wall_s=round(time.monotonic() - t0, 2))
            except Exception as e:  # noqa: BLE001 - a job error is data for the client, never a crash
                code = getattr(e, "code", "E_JOB")
                self._set(jid, status="error", error={"code": code, "message": str(e)},
                          wall_s=round(time.monotonic() - t0, 2))
            finally:
                self._q.task_done()

    def wait(self, jid: str, timeout: float = 600.0) -> dict[str, Any]:
        """Block until the job ends (tests and CLI only)."""
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            j = self.get(jid)
            if j and j["status"] in ("done", "error"):
                return j
            time.sleep(0.05)
        raise TimeoutError(jid)
