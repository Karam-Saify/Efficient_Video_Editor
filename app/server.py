"""Studio server (H-0047): `make studio` -> http://localhost:8000. Endpoint names follow STUDIO-contract §9.

Project store `studio_data/projects/<pid>/` (git-ignored): project.json, words.json, upload/, versions/ (History:
v<N>.json + redo/), notes/v<N>.json. Renders are cached in `cache/<video_id>/studio/{preview,export}/<key>.mp4`,
key = sha256(canonical timeline JSON + render settings), so the same edit never renders twice.
A clip whose bytes equal a `quarantine/dev/` file is dev-only (ADR-0006): the timeline points at that file and
carries the dev-only provenance marker.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app import auth, consent, editor  # editor registers the edit_caption op
from app.jobs import Jobs
from app.tools import STUDIO_OPS, check_params
from src.captions import captions_from_words, words_from_transcript
from src.common import ROOT, cache_dir, probe, read_json, video_id, write_json
from src.edit.history import History
from src.edit.ops import EditContext, OpError, lost_verified, total_ms
from src.recipes import RECIPES_DIR, RecipeError, compile_recipe, load_recipe
from src.validate import DEV_SOURCE_ROOT, validate

SOURCE_ID = "src0"
CANVAS = {"width": 1080, "height": 1920, "fps": 30}
WEB = Path(__file__).resolve().parent / "web"
MAX_BYTES = 200 << 20
MAX_SOURCE_MS = 60_000
LANGS = ("ar", "en", "auto")
UI_LANGS = ("en", "ar")
RENDER = {"preview": {"size": (540, 960), "preset": "ultrafast", "crf": 28},
          "export": {"size": (1080, 1920), "preset": "veryfast", "crf": 20}}
RENDER_GRAPH = 3  # bump when the filter graph changes so cached renders are not reused (H-0047; 3: H-0048 look)
REMIX_COUNT = 3
_FILE = re.compile(r"^[0-9a-f]{16}\.mp4$")
UPLOAD_PATH = "/api/projects"
MULTIPART_SLACK = 1 << 16  # multipart headers and boundaries around the file part


def data_root() -> Path:
    return Path(os.environ.get("STUDIO_DATA", ROOT / "studio_data")).resolve()


def asr_model() -> str:
    return os.environ.get("STUDIO_ASR_MODEL", "large-v3-turbo")



def verified_warning(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any] | None:
    """H-0058 / STATE R3: a note `warn` when an op removed captions a person checked (src.edit.ops.lost_verified)."""
    lost = lost_verified(before, after)
    return {"key": "warn.verified_removed", "vars": {"count": len(lost), "lost": lost}} if lost else None

class ApiError(Exception):
    def __init__(self, status: int, code: str, detail: str) -> None:
        super().__init__(detail)
        self.status, self.code, self.detail = status, code, detail


def run_ingest(video: Path, language: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """ASR via the ingest CLI (cached in cache/<video_id>/). Tests replace this function."""
    from src.ingest.__main__ import transcript_name

    model = asr_model()
    cmd = [sys.executable, "-m", "src.ingest", str(video), "--model", model, "--language", language, "--no-scenes"]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        raise ApiError(500, "E_INGEST", (r.stderr.strip().splitlines() or [f"exit {r.returncode}"])[-1])
    d = cache_dir(video_id(video))
    return read_json(d / "meta.json"), read_json(d / transcript_name(model, language))


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _dev_match(upload: Path, digest: str) -> Path | None:
    d = ROOT / DEV_SOURCE_ROOT
    size = upload.stat().st_size
    for p in sorted(d.glob("*.mp4")) if d.is_dir() else []:
        if p.stat().st_size == size and _sha256(p) == digest:
            return p
    return None


def _too_big() -> JSONResponse:
    return JSONResponse({"error": {"code": "E_LIMIT", "message_key": "error.E_LIMIT",
                                   "detail": f"the video is larger than {MAX_BYTES >> 20} MB"}}, status_code=413)


class BodyLimit:
    """Pure ASGI middleware: counts upload bytes while they stream in and answers 413 E_LIMIT as soon as
    MAX_BYTES (+ multipart overhead) is passed, so Starlette never spools an oversized body to disk."""

    def __init__(self, app: Any) -> None:
        self.app = app

    async def __call__(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope["type"] != "http" or scope["method"] != "POST" or scope["path"] != UPLOAD_PATH:
            await self.app(scope, receive, send)
            return
        limit = MAX_BYTES + MULTIPART_SLACK
        cl = dict(scope.get("headers") or []).get(b"content-length", b"")
        if cl.isdigit() and int(cl) > limit:
            await _too_big()(scope, receive, send)
            return
        seen, tripped = 0, False

        async def recv() -> dict[str, Any]:
            nonlocal seen, tripped
            if tripped:
                return {"type": "http.disconnect"}
            msg = await receive()
            if msg["type"] == "http.request":
                seen += len(msg.get("body", b""))
                if seen > limit:
                    tripped = True
                    return {"type": "http.disconnect"}
            return msg

        async def snd(msg: dict[str, Any]) -> None:
            if not tripped:
                await send(msg)

        try:
            await self.app(scope, recv, snd)
        except Exception:
            if not tripped:
                raise
        if tripped:
            await _too_big()(scope, receive, send)


def canonical(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


class Studio:
    def __init__(self) -> None:
        self.jobs = Jobs()
        self.lock = threading.RLock()
        self.render_jobs: dict[str, str] = {}  # render key -> job id

    # ---- store -------------------------------------------------------------------------------------------------
    def pdir(self, pid: str) -> Path:
        if not re.fullmatch(r"[0-9a-f]{12}-(ar|en|auto)", pid):
            raise ApiError(404, "E_NOT_FOUND", "no such project")
        d = data_root() / "projects" / pid
        if not (d / "project.json").is_file():
            raise ApiError(404, "E_NOT_FOUND", "no such project")
        return d

    def meta(self, pid: str) -> dict[str, Any]:
        return read_json(self.pdir(pid) / "project.json")

    def hist(self, pid: str) -> History:
        return History(self.pdir(pid) / "versions")

    def ctx(self, pid: str) -> EditContext:
        m = self.meta(pid)
        words = read_json(self.pdir(pid) / "words.json")
        return EditContext(words=tuple(words), source_id=SOURCE_ID, base_dir=ROOT, allow_dev=m["dev_only"])

    def note(self, pid: str, n: int) -> dict[str, Any]:
        p = self.pdir(pid) / "notes" / f"v{n}.json"
        return read_json(p) if p.is_file() else {"key": "note.generic", "vars": {}}

    # ---- create --------------------------------------------------------------------------------------------------
    def create(self, upload: Path, filename: str, spoken: str, ui: str,
               consent_rec: dict[str, Any] | None = None) -> tuple[str, str]:
        try:  # ffprobe before anything else: a long or unreadable upload never reaches ASR
            dur_s = float(probe(upload)["duration"])
        except FileNotFoundError:  # ffprobe itself is not installed (H-0047 review residual)
            upload.unlink(missing_ok=True)
            raise ApiError(503, "E_TOOL_MISSING", "ffprobe is not installed on the server") from None
        except (subprocess.CalledProcessError, KeyError, ValueError, TypeError):
            upload.unlink(missing_ok=True)
            raise ApiError(400, "E_MEDIA", "the upload is not a readable video") from None
        if dur_s * 1000 > MAX_SOURCE_MS:
            upload.unlink(missing_ok=True)
            raise ApiError(400, "E_LIMIT", f"video is {dur_s:.0f} s; the limit is {MAX_SOURCE_MS // 1000} s")
        digest = _sha256(upload)
        pid = f"{digest[:12]}-{spoken}"
        d = data_root() / "projects" / pid
        (d / "upload").mkdir(parents=True, exist_ok=True)
        dev = _dev_match(upload, digest)
        if consent_rec is not None:
            consent.log(data_root(), pid, consent_rec)
        suffix = Path(filename).suffix.lower()
        ext = suffix if re.fullmatch(r"\.[a-z0-9]{1,5}", suffix) else ".mp4"
        if dev is None:
            src = d / "upload" / f"source{ext}"
            shutil.move(upload, src)
        else:
            upload.unlink()
            src = dev
        if not src.resolve().is_relative_to(ROOT):
            raise ApiError(400, "E_STORE", "STUDIO_DATA must be inside the repo (timeline paths are repo-relative)")

        def job(progress: Any) -> dict[str, Any]:
            progress(0.05)
            meta, tr = run_ingest(src, spoken)
            progress(0.8)
            dur = int(meta["duration"] * 1000)
            if dur > MAX_SOURCE_MS:
                raise ApiError(400, "E_LIMIT", f"video is {dur / 1000:.0f} s; the limit is {MAX_SOURCE_MS // 1000} s")
            words = words_from_transcript(tr, SOURCE_ID)
            rel = src.resolve().relative_to(ROOT).as_posix()
            clips = [{"id": "c1", "source": SOURCE_ID, "in_ms": 0, "out_ms": dur}]
            tl = {"version": "0.1", "canvas": dict(CANVAS), "target_duration_ms": dur,
                  "sources": [{"id": SOURCE_ID, "path": rel, "duration_ms": dur, "has_audio": bool(meta["has_audio"])}],
                  "tracks": {"video": clips, "captions": captions_from_words(words, clips, SOURCE_ID)},
                  "provenance": {"selection": f"app.studio import language={tr['language']}"
                                 + (" ADR-0006 dev-only" if dev else "")}}
            issues = validate(tl, ROOT, allow_dev=dev is not None)
            if issues:
                raise ApiError(500, "E_INVALID", "; ".join(map(str, issues)))
            with self.lock:
                write_json(d / "words.json", words)
                write_json(d / "project.json", {
                    "id": pid, "filename": Path(filename).name, "video_id": video_id(src), "dev_only": dev is not None,
                    "language": {"ui": ui, "spoken": spoken, "detected": tr["language"]},
                    "source": {"path": rel, "duration_ms": dur, "width": meta.get("width"),
                               "height": meta.get("height"), "has_audio": bool(meta["has_audio"])},
                    **({"consent": consent_rec} if consent_rec is not None else {})})
                h = History(d / "versions")
                h.clear()
                shutil.rmtree(d / "notes", ignore_errors=True)
                self._save(pid, h, tl, {"key": "note.import", "vars": {
                    "seconds": round(dur / 1000, 1), "language": tr["language"], "words": len(words)}})
            progress(0.9)
            self.queue_render(pid, "preview")
            return self.view(pid)

        return pid, self.jobs.submit("ingest", job)

    def _save(self, pid: str, h: History, tl: dict[str, Any], note: dict[str, Any]) -> int:
        n = h.save(tl)
        write_json(self.pdir(pid) / "notes" / f"v{n}.json", note)
        return n

    # ---- ops / undo / redo ---------------------------------------------------------------------------------------
    def apply(self, pid: str, op: str, params: dict[str, Any]) -> dict[str, Any]:
        with self.lock:
            p = check_params(op, params)
            h = self.hist(pid)
            _, before = h.head()
            after = STUDIO_OPS[op]["fn"](before, self.ctx(pid), **p)
            issues = validate(after, ROOT, allow_dev=self.meta(pid)["dev_only"])
            if issues:
                raise OpError("E_OP_INVALID", "the edit is invalid", [str(i) for i in issues])
            note = STUDIO_OPS[op]["explain"](p, before, after)
            if op != "edit_caption" and (warn := verified_warning(before, after)):
                note = {**note, "warn": warn}
            n = self._save(pid, h, after, {**note, "op": op})
        jid = self.queue_render(pid, "preview")
        return {"version": n, "note": note, "job_id": jid, "project": self.view(pid)}

    def step(self, pid: str, which: str) -> dict[str, Any]:
        with self.lock:
            h = self.hist(pid)
            if which == "undo":
                n, _ = h.head()
                moved = self.note(pid, n)
                h.undo()
            else:
                h.redo()
                n, _ = h.head()
                moved = self.note(pid, n)
        note = {"key": f"note.{which}", "vars": {"what": {"key": moved["key"], "vars": moved.get("vars", {})}}}
        return {"note": note, "job_id": self.queue_render(pid, "preview"), "project": self.view(pid)}

    # ---- render --------------------------------------------------------------------------------------------------
    def render_key(self, tl: dict[str, Any], kind: str) -> str:
        key = canonical(tl) + canonical({**RENDER[kind], "graph": RENDER_GRAPH})
        return hashlib.sha256(key.encode()).hexdigest()[:16]

    def render_path(self, pid: str, kind: str, key: str) -> Path:
        return cache_dir(self.meta(pid)["video_id"]) / "studio" / kind / f"{key}.mp4"

    @staticmethod
    def variant(tl: dict[str, Any], which: str | None) -> dict[str, Any]:
        """`before` = the head without its look (the before/after toggle); same render path, so usually cached."""
        if which == "before":
            return {k: v for k, v in tl.items() if k != "look"}
        return tl

    def queue_render(self, pid: str, kind: str, which: str | None = None) -> str | None:
        from src.render import render

        _, tl = self.hist(pid).head()
        tl = self.variant(tl, which)
        key = self.render_key(tl, kind)
        out = self.render_path(pid, kind, key)
        dev = self.meta(pid)["dev_only"]
        with self.lock:
            jid = self.render_jobs.get(key)
            if jid and (j := self.jobs.get(jid)) and j["status"] in ("queued", "running", "done") and \
                    (j["status"] != "done" or out.is_file()):
                return jid

            def job(progress: Any) -> dict[str, Any]:
                t0 = time.monotonic()
                if not out.is_file():
                    s = RENDER[kind]
                    tmp = out.with_name(f"{key}.part.mp4")
                    render(tl, tmp, s["preset"], s["crf"], allow_dev=dev, size=s["size"], progress=progress)
                    tmp.replace(out)
                    tmp.with_suffix(".ass").unlink(missing_ok=True)
                p = probe(out)
                res = {"url": f"/api/projects/{pid}/files/{kind}/{key}.mp4", "width": p.get("width"),
                       "height": p.get("height"), "duration_ms": total_ms(tl), "size_bytes": out.stat().st_size}
                self._log({"kind": kind, "project": pid, "key": key, "wall_s": round(time.monotonic() - t0, 2),
                           "timeline_ms": total_ms(tl)})
                return res

            jid = self.jobs.submit(kind, job)
            self.render_jobs[key] = jid
            return jid

    def _log(self, row: dict[str, Any]) -> None:
        p = data_root() / "jobs.jsonl"
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%S"), **row}, ensure_ascii=False) + "\n")

    # ---- remix ---------------------------------------------------------------------------------------------------
    def remix(self, pid: str) -> list[dict[str, Any]]:
        """Up to REMIX_COUNT recipes that compile on this source, ranked by code: fewest unrendered fields, then
        the smallest gap between the recipe's length target and the source duration, then id."""
        m, words = self.meta(pid), read_json(self.pdir(pid) / "words.json")
        src = {"kind": "video", **{k: m["source"][k] for k in ("path", "duration_ms", "has_audio")}}
        rows = []
        for f in sorted(RECIPES_DIR.glob("*.json")):
            try:
                r = load_recipe(f)
                res = compile_recipe(r, {}, words, src, allow_dev=m["dev_only"], base_dir=ROOT)
            except (RecipeError, OSError, ValueError):  # a broken recipe file is skipped, never a 500
                continue
            gap = abs(res["fill"]["length_s"] * 1000 - m["source"]["duration_ms"])
            rows.append(((len(res["unrendered"]), gap, r["id"]),
                         {"recipe": r["id"], "title": r.get("name", r["id"]),
                          "seconds": round(total_ms(res["timeline"]) / 1000, 1)}))
        return [row for _, row in sorted(rows, key=lambda x: x[0])[:REMIX_COUNT]]

    # ---- view ----------------------------------------------------------------------------------------------------
    def view(self, pid: str) -> dict[str, Any]:
        m, h = self.meta(pid), self.hist(pid)
        n, tl = h.head()
        key = self.render_key(tl, "preview")
        out = self.render_path(pid, "preview", key)
        jid = self.render_jobs.get(key)
        status = "ready" if out.is_file() else ("rendering" if jid else "stale")
        effects = tl["tracks"].get("effects", [])
        caps = tl["tracks"].get("captions", [])
        before = None
        if "look" in tl:
            bkey = self.render_key(self.variant(tl, "before"), "preview")
            bready = self.render_path(pid, "preview", bkey).is_file()
            bjid = self.render_jobs.get(bkey)
            before = {"status": "ready" if bready else ("rendering" if bjid else "stale"), "job_id": bjid,
                      "url": f"/api/projects/{pid}/files/preview/{bkey}.mp4" if bready else None}
        return {
            "id": pid, "status": "ready", "dev_only": m["dev_only"], "language": m["language"],
            "filename": m["filename"], "source": m["source"], "head": n,
            "can_undo": len(h.versions()) > 1, "can_redo": bool(h.redo_versions()),
            "versions": [{"n": v, "note": self.note(pid, v)} for v in h.versions()],
            "preview": {"status": status, "url": f"/api/projects/{pid}/files/preview/{key}.mp4" if status == "ready"
                        else None, "job_id": jid},
            "before": before,
            "summary": {"duration_ms": total_ms(tl),
                        "clips": [{k: c[k] for k in ("id", "in_ms", "out_ms")} for c in tl["tracks"]["video"]],
                        "captions": len(caps), "caption_style": caps[0].get("style", "clean") if caps else None,
                        "zooms": [e["at_ms"] for e in effects if e.get("type") == "zoom"],
                        "look": tl.get("look"), "caption_layout": tl.get("caption_layout"),
                        "caption_animation": tl.get("caption_animation", {}).get("type", "none"),
                        "recipe": tl.get("provenance", {}).get("recipe", {}).get("id")},
        }


def create_app(limits: dict[str, tuple[int, int]] | None = None) -> FastAPI:
    st = Studio()
    api = FastAPI(title="Studio", docs_url=None, redoc_url=None)
    api.state.studio = st
    api.add_middleware(BodyLimit)
    token, created = auth.load_token(data_root())  # H-0050: every /api call needs it (app/auth.py)
    where = "from STUDIO_TOKEN" if os.environ.get("STUDIO_TOKEN", "").strip() else \
        f"{'new, ' if created else ''}stored in {data_root() / 'token'}"
    print(f"Studio token ({where}). Open: http://localhost:8000/?t={token}", file=sys.stderr, flush=True)
    api.state.limiter = auth.RateLimiter(limits)
    api.add_middleware(auth.Guard, token=token, limiter=api.state.limiter,  # added last = outermost
                       secure_cookie=os.environ.get("STUDIO_SECURE_COOKIE") == "1")

    @api.exception_handler(ApiError)
    async def _api_err(_: Request, e: ApiError) -> JSONResponse:
        return JSONResponse({"error": {"code": e.code, "message_key": f"error.{e.code}", "detail": e.detail}},
                            status_code=e.status)

    @api.exception_handler(OpError)
    async def _op_err(_: Request, e: OpError) -> JSONResponse:
        return JSONResponse({"error": {"code": e.code, "message_key": f"error.{e.code}", "detail": str(e)}},
                            status_code=400)

    @api.get("/")
    def index() -> FileResponse:
        return FileResponse(WEB / "index.html", headers={"Cache-Control": "no-store"})

    @api.post(UPLOAD_PATH)
    async def create(file: UploadFile = File(...), spoken_language: str = Form("auto"),  # noqa: B008
                     ui_language: str = Form("en"), consent_given: str = Form("", alias="consent")
                     ) -> dict[str, Any]:
        if spoken_language not in LANGS:
            raise ApiError(400, "E_PARAM", f"spoken_language must be one of {', '.join(LANGS)}")
        if ui_language not in UI_LANGS:
            raise ApiError(400, "E_PARAM", f"ui_language must be one of {', '.join(UI_LANGS)}")
        if not consent.accepted(consent_given):  # H-0050: nothing is stored without the uploader's consent
            raise ApiError(400, "E_CONSENT", "tick 'I own or have permission to use this footage' (consent=true)")
        tmp_dir = data_root() / "incoming"
        tmp_dir.mkdir(parents=True, exist_ok=True)
        tmp = tmp_dir / f"{time.monotonic_ns()}.part"
        size = 0
        with tmp.open("wb") as f:
            while chunk := await file.read(1 << 20):
                size += len(chunk)
                if size > MAX_BYTES:
                    f.close()
                    tmp.unlink()
                    raise ApiError(413, "E_LIMIT", f"the video is larger than {MAX_BYTES >> 20} MB")
                f.write(chunk)
        if size == 0:
            tmp.unlink()
            raise ApiError(400, "E_PARAM", "the upload is empty")
        name = file.filename or "upload.mp4"
        pid, jid = st.create(tmp, name, spoken_language, ui_language, consent.record(ui_language, name))
        return {"project_id": pid, "job_id": jid}

    @api.get("/api/projects/{pid}")
    def get_project(pid: str) -> dict[str, Any]:
        return st.view(pid)

    @api.post("/api/projects/{pid}/ops")
    async def post_op(pid: str, request: Request) -> dict[str, Any]:
        try:
            body = await request.json()
        except ValueError:  # includes JSONDecodeError and bad UTF-8
            raise ApiError(400, "E_PARAM", "body must be JSON {op, params}") from None
        if not isinstance(body, dict) or not isinstance(body.get("op"), str):
            raise ApiError(400, "E_PARAM", "body must be {op, params}")
        return st.apply(pid, body["op"], body.get("params") or {})

    @api.post("/api/projects/{pid}/undo")
    def undo(pid: str) -> dict[str, Any]:
        return st.step(pid, "undo")

    @api.post("/api/projects/{pid}/redo")
    def redo(pid: str) -> dict[str, Any]:
        return st.step(pid, "redo")

    @api.post("/api/projects/{pid}/preview")
    def preview(pid: str, variant: str = "") -> dict[str, Any]:
        if variant not in ("", "before"):
            raise ApiError(400, "E_PARAM", "variant must be empty or 'before'")
        return {"job_id": st.queue_render(pid, "preview", variant or None)}

    @api.post("/api/projects/{pid}/export")
    def export(pid: str) -> dict[str, Any]:
        return {"job_id": st.queue_render(pid, "export")}

    @api.get("/api/projects/{pid}/remix")
    def remix(pid: str) -> list[dict[str, Any]]:
        return st.remix(pid)

    @api.get("/api/projects/{pid}/files/{kind}/{name}")
    def files(pid: str, kind: str, name: str, download: int = 0) -> FileResponse:
        if kind not in RENDER or not _FILE.match(name):
            raise ApiError(404, "E_NOT_FOUND", "no such file")
        p = st.render_path(pid, kind, name[:-4])
        if not p.is_file():
            raise ApiError(404, "E_NOT_FOUND", "no such file")
        fn = f"short-{pid[:6]}-{name[:6]}.mp4" if download else None
        return FileResponse(p, media_type="video/mp4", filename=fn)

    @api.get("/api/jobs/{jid}")
    def job(jid: str) -> dict[str, Any]:
        j = st.jobs.get(jid)
        if j is None:
            raise ApiError(404, "E_NOT_FOUND", "no such job")
        return j

    editor.install(api, st)  # H-0050: GET /api/projects/{pid}/captions
    api.mount("/static", StaticFiles(directory=WEB), name="static")
    return api
