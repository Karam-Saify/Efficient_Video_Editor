"""H-0047 Studio skeleton: History redo, core ops, and the HTTP flow upload -> ops -> undo/redo -> export.

ASR is replaced by a fixed transcript (run_ingest monkeypatched); the clip is a 20 s ffmpeg test pattern, so the
flow is deterministic and needs no model download. Renders are real (FFmpeg + libass).
"""
from __future__ import annotations

import json
import shutil
import subprocess
import uuid
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402

from app import server  # noqa: E402
from app.tools import STUDIO_OPS, auto_edit, auto_zoom, check_params, recipe_ids, removable_silence_ms  # noqa: E402
from src.common import ROOT, probe  # noqa: E402
from src.edit.history import History  # noqa: E402
from src.edit.ops import EditContext, OpError, total_ms  # noqa: E402

DUR_S = 20.0
TEST_TOKEN = "test-token-h0050"
OK = {"consent": "true"}  # H-0050: every upload carries the consent flag


def _transcript() -> dict[str, Any]:
    """Words every 0.4 s, 'um' at 3.0 s, silence 8-10 s and after 18 s."""
    words, t = [], 0.3
    while t < 18.0:
        if not 8.0 <= t < 10.0:
            words.append({"w": "um" if abs(t - 3.1) < 0.2 else "word", "start": round(t, 2), "end": round(t + 0.3, 2)})
        t += 0.4
    return {"language": "en", "language_probability": 1.0,
            "segments": [{"text": " ".join(w["w"] for w in words), "start": 0.3, "end": 18.0, "words": words}]}


@pytest.fixture(scope="module")
def clip(tmp_path_factory: pytest.TempPathFactory) -> Path:
    p = tmp_path_factory.mktemp("clip") / "clip.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=size=360x640:rate=30:d={DUR_S}",
                    "-f", "lavfi", "-i", f"sine=frequency=440:d={DUR_S}", "-c:v", "libx264", "-preset", "ultrafast",
                    "-c:a", "aac", "-shortest", str(p)], check=True)
    return p


@pytest.fixture()
def client(clip: Path, monkeypatch: pytest.MonkeyPatch):  # noqa: ANN201
    data = ROOT / "studio_data" / f"_test-{uuid.uuid4().hex[:8]}"
    monkeypatch.setenv("STUDIO_DATA", str(data))
    monkeypatch.setenv("STUDIO_TOKEN", TEST_TOKEN)  # H-0050: every /api call needs the token

    def fake_ingest(video: Path, language: str) -> tuple[dict[str, Any], dict[str, Any]]:
        p = probe(video)
        return {"duration": DUR_S, "has_audio": True, "width": p.get("width"), "height": p.get("height")}, _transcript()

    monkeypatch.setattr(server, "run_ingest", fake_ingest)
    app = server.create_app()
    with TestClient(app, headers={"X-Studio-Token": TEST_TOKEN}) as c:
        c.studio = app.state.studio  # type: ignore[attr-defined]
        yield c
    vids = {json.loads(p.read_text())["video_id"] for p in data.glob("projects/*/project.json")}
    shutil.rmtree(data, ignore_errors=True)
    for v in vids:
        shutil.rmtree(ROOT / "cache" / v, ignore_errors=True)


def _wait(c: TestClient, jid: str) -> dict[str, Any]:
    j = c.studio.jobs.wait(jid, 300)
    assert j["status"] == "done", j
    return j


# ---- History redo ---------------------------------------------------------------------------------------------
def test_history_redo_restores_undone_versions_in_order_and_save_drops_redo(tmp_path: Path) -> None:
    h = History(tmp_path / "h")
    tls = [{"v": i} for i in range(3)]
    for t in tls:
        h.save(t)
    assert h.undo() == tls[1] and h.undo() == tls[0]
    assert h.redo_versions() == [1, 2]
    assert h.redo() == tls[1] and h.head() == (1, tls[1])
    assert h.save({"v": 9}) == 2 and h.redo_versions() == []
    with pytest.raises(OpError, match="E_OP_REDO"):
        h.redo()


# ---- ops (pure, code-computed numbers) ------------------------------------------------------------------------
def _base(clip: Path) -> tuple[dict[str, Any], EditContext]:
    from src.captions import captions_from_words, words_from_transcript

    words = words_from_transcript(_transcript(), "src0")
    clips = [{"id": "c1", "source": "src0", "in_ms": 0, "out_ms": 20000}]
    tl = {"version": "0.1", "canvas": {"width": 1080, "height": 1920, "fps": 30}, "target_duration_ms": 20000,
          "sources": [{"id": "src0", "path": "x.mp4", "duration_ms": 20000, "has_audio": True}],
          "tracks": {"video": clips, "captions": captions_from_words(words, clips, "src0")}}
    return tl, EditContext(words=tuple(words), source_id="src0", base_dir=None)


def test_auto_edit_cuts_filler_and_silence_deterministically(clip: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import app.tools as tools

    monkeypatch.setattr(tools.edit_ops, "_checked", lambda tl, ctx: tl)  # no file on disk for "x.mp4"
    tl, ctx = _base(clip)
    assert removable_silence_ms(tl, ctx) > 3000
    a, b = auto_edit(tl, ctx), auto_edit(tl, ctx)
    assert a == b and total_ms(a) < total_ms(tl) - 3000
    assert all("um" not in c["text"].split() for c in a["tracks"]["captions"])
    assert any("um" in c["text"].split() for c in tl["tracks"]["captions"])


def test_auto_zoom_spacing_and_replacement(clip: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import app.tools as tools

    monkeypatch.setattr(tools.edit_ops, "_checked", lambda tl, ctx: tl)
    tl, ctx = _base(clip)
    hi = auto_zoom(tl, ctx, "high")
    ats = [e["at_ms"] for e in hi["tracks"]["effects"]]
    assert ats == sorted(ats) and all(b - a >= 2500 for a, b in zip(ats, ats[1:], strict=False)) and ats[0] >= 1000
    lo = auto_zoom(hi, ctx, "low")
    assert len(lo["tracks"]["effects"]) < len(ats)  # replaces, never stacks


def test_check_params_rejects_unknown_op_param_and_enum() -> None:
    with pytest.raises(OpError, match="E_OP_UNKNOWN"):
        check_params("nope", {})
    with pytest.raises(OpError, match="E_OP_PARAM"):
        check_params("auto_zoom", {"intensity": "max"})
    with pytest.raises(OpError, match="E_OP_PARAM"):
        check_params("auto_edit", {"x": 1})
    assert check_params("auto_zoom", {}) == {"intensity": "medium"}
    assert set(STUDIO_OPS) == {"auto_edit", "set_caption_style", "auto_zoom", "apply_recipe", "set_look",
                               "set_caption_position", "set_caption_animation", "edit_caption"}


# ---- HTTP flow ------------------------------------------------------------------------------------------------
def test_full_flow_upload_ops_undo_redo_export(client: TestClient, clip: Path) -> None:
    assert client.get("/").status_code == 200
    with clip.open("rb") as f:
        r = client.post("/api/projects", files={"file": ("clip.mp4", f, "video/mp4")},
                        data={"spoken_language": "en", "ui_language": "ar", "consent": "true"})
    assert r.status_code == 200, r.text
    pid, jid = r.json()["project_id"], r.json()["job_id"]
    proj = _wait(client, jid)["result"]
    assert proj["head"] == 0 and proj["versions"][0]["note"]["key"] == "note.import"
    assert proj["language"] == {"ui": "ar", "spoken": "en", "detected": "en"}

    def op(name: str, **params: Any) -> dict[str, Any]:
        r = client.post(f"/api/projects/{pid}/ops", json={"op": name, "params": params})
        assert r.status_code == 200, r.text
        return r.json()

    a = op("auto_edit")
    assert a["note"]["key"] in ("note.auto_edit", "note.auto_edit_pos") and a["note"]["vars"]["removed_s"] > 3
    assert a["project"]["summary"]["caption_layout"]["auto"] is True  # H-0048: Auto band runs after auto edit
    pv = _wait(client, a["job_id"])["result"]
    assert (pv["width"], pv["height"]) == (540, 960)
    assert client.get(pv["url"]).status_code == 200
    op("set_caption_style", preset="bold_box")
    z = op("auto_zoom", intensity="medium")
    assert z["note"]["vars"]["count"] >= 1 and z["project"]["summary"]["zooms"]
    remix = client.get(f"/api/projects/{pid}/remix").json()
    assert 1 <= len(remix) <= 3 and remix == client.get(f"/api/projects/{pid}/remix").json()
    rx = op("apply_recipe", recipe=remix[0]["recipe"])
    assert rx["project"]["summary"]["recipe"] == remix[0]["recipe"] and rx["version"] == 4

    u1 = client.post(f"/api/projects/{pid}/undo").json()
    assert u1["note"]["vars"]["what"]["key"] == "note.apply_recipe"
    u2 = client.post(f"/api/projects/{pid}/undo").json()
    assert u2["project"]["head"] == 2 and u2["project"]["can_redo"]
    rd = client.post(f"/api/projects/{pid}/redo").json()
    assert rd["project"]["head"] == 3 and rd["note"]["vars"]["what"]["key"] == "note.auto_zoom"
    assert rd["project"]["summary"]["zooms"] == z["project"]["summary"]["zooms"]

    ex = client.post(f"/api/projects/{pid}/export").json()
    res = _wait(client, ex["job_id"])["result"]
    assert (res["width"], res["height"]) == (1080, 1920) and res["size_bytes"] > 0
    d = client.get(res["url"] + "?download=1")
    assert d.status_code == 200 and "attachment" in d.headers.get("content-disposition", "")
    again = client.post(f"/api/projects/{pid}/export").json()["job_id"]
    assert _wait(client, again)["result"]["url"] == res["url"]  # cached by timeline hash


def test_errors_are_coded_json_never_tracebacks(client: TestClient) -> None:
    r = client.get("/api/projects/../../etc")
    assert r.status_code == 404
    r = client.get("/api/projects/0123456789ab-en")
    assert r.status_code == 404 and r.json()["error"]["code"] == "E_NOT_FOUND"
    assert client.get("/api/jobs/j999").json()["error"]["code"] == "E_NOT_FOUND"
    r = client.post("/api/projects", files={"file": ("a.mp4", b"x", "video/mp4")}, data={"spoken_language": "fr"})
    assert r.status_code == 400 and r.json()["error"]["code"] == "E_PARAM"


# ---- render path (preview = same graph at 540x960) -------------------------------------------------------------
def test_preview_graph_runs_at_output_size_and_zoom_crop_is_windowed(tmp_path: Path) -> None:
    from src.render import build_command, write_ass

    model = {"output": {"width": 1080, "height": 1920, "fps": 30},
             "sources": {"src0": {"path": "x.mp4", "has_audio": True}},
             "clips": [{"source": "src0", "in": 0.0, "out": 10.0}],
             "zooms": [{"at": 2.0, "end": 2.8, "scale": 1.15}],
             "captions": {"items": [{"start": 0.0, "end": 1.0, "text": "hi"}]}}
    graph = build_command(model, tmp_path / "o.mp4", tmp_path / "o.ass", "ultrafast", 28, (540, 960))[
        build_command(model, tmp_path / "o.mp4", None, "ultrafast", 28).index("-filter_complex") + 1]
    assert "crop=540:960" in graph and "scale=540:960" in graph and "1080:1920" not in graph
    assert "trim=start=1.966667:end=2.833333,crop=w=trunc(iw/1.15/2)*2" in graph
    full = " ".join(build_command(model, tmp_path / "o.mp4", None, "veryfast", 20))
    assert "1080:1920" in full
    write_ass(model, tmp_path / "o.ass")
    assert "PlayResY: 1920" in (tmp_path / "o.ass").read_text(encoding="utf-8")


# ---- H-0047 review fixes -----------------------------------------------------------------------------------------
@pytest.mark.parametrize("bad", ["schemas/timeline.schema.json", "../x.json", "/etc/x.json",
                                 "../schemas/timeline.schema.json", "recipes/R01-one-tip.json", "", 3, None])
def test_recipe_param_is_an_id_enum_never_a_path(bad: Any) -> None:
    from app.tools import recipe_ids
    assert "R01" in recipe_ids() and "photos_to_video" in recipe_ids()
    with pytest.raises(OpError) as e:
        check_params("apply_recipe", {"recipe": bad})
    assert e.value.code == "E_OP_PARAM"
    ok = recipe_ids()[0]
    assert check_params("apply_recipe", {"recipe": ok}) == {"recipe": ok}


def test_apply_recipe_rejects_a_path_even_without_check_params() -> None:
    from app.tools import apply_recipe
    with pytest.raises(OpError) as e:
        apply_recipe({"sources": [{}]}, None, "schemas/timeline.schema.json")  # type: ignore[arg-type]
    assert e.value.code == "E_OP_PARAM"


def test_invalid_json_body_and_broken_recipe_files_give_coded_errors(client: TestClient, tmp_path: Path,
                                                                    monkeypatch: pytest.MonkeyPatch) -> None:
    from app import tools
    for body in (b"{not json", b"\xff\xfe", b"[1, 2]"):
        r = client.post("/api/projects/0123456789ab-en/ops", content=body, headers={"content-type": "application/json"})
        assert r.status_code == 400 and r.json()["error"]["code"] == "E_PARAM", body
    (tmp_path / "a.json").write_text("{broken", encoding="utf-8")
    (tmp_path / "b.json").write_text('{"id": "B"}', encoding="utf-8")
    monkeypatch.setattr(tools, "RECIPES_DIR", tmp_path)
    assert tools.recipe_ids() == ["B"]

    def broken(ref: Any) -> Any:
        raise json.JSONDecodeError("Expecting value", "{broken", 1)

    monkeypatch.setattr(tools, "load_recipe", broken)
    with pytest.raises(OpError) as e:
        tools.apply_recipe({"sources": [{}]}, None, "B")  # type: ignore[arg-type]
    assert e.value.code == "E_RECIPE_INVALID"


def test_upload_limit_is_enforced_while_streaming(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(server, "MAX_BYTES", 1000)
    monkeypatch.setattr(server, "MULTIPART_SLACK", 0)
    monkeypatch.setattr(server, "run_ingest", lambda *a: pytest.fail("ingest must not run"))
    r = client.post("/api/projects", files={"file": ("a.mp4", b"\0" * 5000, "video/mp4")})
    assert r.status_code == 413 and r.json()["error"]["code"] == "E_LIMIT"
    b = "XyZb0und"
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"a.mp4\"\r\n"
            f"Content-Type: video/mp4\r\n\r\n").encode() + b"\0" * 5000 + f"\r\n--{b}--\r\n".encode()
    chunks = (body[i:i + 512] for i in range(0, len(body), 512))  # no Content-Length: chunked transfer
    r = client.post("/api/projects", content=chunks, headers={"content-type": f"multipart/form-data; boundary={b}"})
    assert r.status_code == 413 and r.json()["error"]["code"] == "E_LIMIT"
    assert not list((server.data_root() / "incoming").glob("*.part"))


def test_a_61_s_clip_is_rejected_by_ffprobe_before_ingest(client: TestClient, tmp_path: Path,
                                                         monkeypatch: pytest.MonkeyPatch) -> None:
    p = tmp_path / "long.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:size=32x32:rate=1:d=61",
                    "-c:v", "libx264", "-preset", "ultrafast", str(p)], check=True)
    monkeypatch.setattr(server, "run_ingest", lambda *a: pytest.fail("ingest must not run"))
    r = client.post("/api/projects", files={"file": ("long.mp4", p.read_bytes(), "video/mp4")}, data=OK)
    assert r.status_code == 400 and r.json()["error"]["code"] == "E_LIMIT", r.text
    r = client.post("/api/projects", files={"file": ("x.mp4", b"not a video", "video/mp4")}, data=OK)
    assert r.status_code == 400 and r.json()["error"]["code"] == "E_MEDIA", r.text
    assert not list((server.data_root() / "incoming").glob("*.part"))


def test_ui_language_is_allowlisted_and_empty_upload_rejected(client: TestClient, clip: Path) -> None:
    for ui in ("<img src=x onerror=alert(1)>", "fr", "EN"):  # an empty field falls back to the default "en"
        r = client.post("/api/projects", files={"file": ("a.mp4", clip.read_bytes(), "video/mp4")},
                        data={"ui_language": ui})
        assert r.status_code == 400 and r.json()["error"]["code"] == "E_PARAM", ui
    r = client.post("/api/projects", files={"file": ("a.mp4", b"", "video/mp4")}, data=OK)
    assert r.status_code == 400 and r.json()["error"]["code"] == "E_PARAM"
    assert "empty" in r.json()["error"]["detail"]
    assert not list((server.data_root() / "incoming").glob("*.part"))


def test_render_progress_drains_a_large_stderr_without_deadlock() -> None:
    import sys
    import threading

    from src.render import run_with_progress
    chatty = ("import sys; sys.stderr.write('x' * (1 << 20)); sys.stderr.flush(); "
              "print('out_time_us=500000'); print('out_time_us=1000000'); sys.exit(int(sys.argv[1]))")
    seen: list[float] = []
    res: dict[str, Any] = {}

    def go() -> None:
        run_with_progress([sys.executable, "-c", chatty, "0"], 1.0, seen.append)
        try:
            run_with_progress([sys.executable, "-c", chatty, "3"], 1.0, seen.append)
        except subprocess.CalledProcessError as e:
            res["err"] = e

    t = threading.Thread(target=go, daemon=True)
    t.start()
    t.join(60)
    assert not t.is_alive(), "render progress deadlocked on a full stderr pipe"
    assert seen[:3] == [0.5, 1.0, 1.0]
    assert res["err"].returncode == 3 and len(res["err"].stderr) == 1 << 20


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_ar_notes_wrap_latin_tokens_in_bidi_isolates() -> None:
    js = (ROOT / "app" / "web" / "app.js").read_text(encoding="utf-8")
    fn = js[js.index("const LABELLED"):]  # t() and its label helpers (H-0048)
    fn = fn[:fn.index("\n}\n", fn.index("function t(key, vars)")) + 3]
    prog = ("const S={ui:'ar'};const T={ar:{'k':'اللغة {language}، {words}'},en:{}};\n" + fn
            + "\nprocess.stdout.write(t('k',{language:'en',words:12}));")
    out = subprocess.run(["node", "-e", prog], capture_output=True, text=True, check=True).stdout
    assert out == "اللغة ⁨en⁩، 12"


# ---- H-0048: enhance lighting, caption position, AR labels, ffprobe missing -------------------------------------
def _upload(client: TestClient, clip: Path) -> str:
    with clip.open("rb") as f:
        r = client.post("/api/projects", files={"file": ("clip.mp4", f, "video/mp4")},
                        data={"spoken_language": "en", "ui_language": "en", "consent": "true"})
    assert r.status_code == 200, r.text
    _wait(client, r.json()["job_id"])
    return r.json()["project_id"]


def test_set_look_is_an_undoable_op_with_a_before_variant(client: TestClient, clip: Path) -> None:
    pid = _upload(client, clip)
    r = client.post(f"/api/projects/{pid}/ops", json={"op": "set_look", "params": {"preset": "warm", "strength": 80}})
    assert r.status_code == 200, r.text
    body = r.json()
    lk = body["project"]["summary"]["look"]
    assert lk["preset"] == "warm" and lk["strength"] == 80 and lk["temperature_k"] < 6500 and lk["denoise"]
    assert body["note"]["key"] == "note.set_look" and body["note"]["vars"]["why"]["key"] == "why.warm"
    pv = _wait(client, body["job_id"])["result"]
    assert (pv["width"], pv["height"]) == (540, 960)
    before = client.get(f"/api/projects/{pid}").json()["before"]
    assert before["status"] == "ready"  # the head without look == v0: its preview is the import preview
    assert before["url"] != pv["url"]
    assert client.post(f"/api/projects/{pid}/preview?variant=before").status_code == 200
    assert client.post(f"/api/projects/{pid}/preview?variant=x").json()["error"]["code"] == "E_PARAM"
    again = client.post(f"/api/projects/{pid}/ops", json={"op": "set_look", "params": {"preset": "auto"}}).json()
    assert again["project"]["summary"]["look"]["strength"] == 60  # default
    u = client.post(f"/api/projects/{pid}/undo").json()
    assert u["project"]["summary"]["look"]["preset"] == "warm"
    u = client.post(f"/api/projects/{pid}/undo").json()
    assert u["project"]["summary"]["look"] is None and u["project"]["before"] is None
    for bad in (101, -1, "50", True, 50.0):
        r = client.post(f"/api/projects/{pid}/ops", json={"op": "set_look", "params": {"strength": bad}})
        assert r.status_code == 400 and r.json()["error"]["code"] == "E_OP_PARAM", bad


def test_caption_position_op_manual_and_auto(client: TestClient, clip: Path) -> None:
    pid = _upload(client, clip)

    def pos(p: str) -> dict[str, Any]:
        r = client.post(f"/api/projects/{pid}/ops", json={"op": "set_caption_position", "params": {"position": p}})
        assert r.status_code == 200, r.text
        return r.json()

    top = pos("top")
    lay = top["project"]["summary"]["caption_layout"]
    assert {k: lay[k] for k in ("position", "auto")} == {"position": "top", "auto": False}
    assert lay["contrast"]["text"] in ("#FFFFFF", "#111111") and 0 <= lay["contrast"]["band_luma"] <= 1  # H-0049
    assert top["note"]["vars"] == {"position": "top", "why": {"key": "why.pos_manual", "vars": {}}}
    auto = pos("auto")["project"]["summary"]["caption_layout"]
    assert auto["auto"] is True and auto["position"] in ("top", "middle", "bottom")
    assert set(auto["text_density"]) == {"top", "middle", "bottom"}
    r = client.post(f"/api/projects/{pid}/ops", json={"op": "set_caption_position", "params": {"position": "left"}})
    assert r.json()["error"]["code"] == "E_OP_PARAM"


def test_dev_clip_with_burned_in_text_gets_captions_off_the_text() -> None:
    """quarantine/dev/Download (5).mp4 has a price tag burned in at 66-83 % height (H-0047 review note)."""
    from src.look import measure, pick_band

    p = ROOT / "quarantine" / "dev" / "Download (5).mp4"
    if not p.is_file():
        pytest.skip("dev clip not present (ADR-0006 internal only)")
    m = measure(p)
    assert m["bands"]["bottom"] > m["bands"]["top"] and pick_band(m["bands"]) != "bottom"


def test_upload_without_ffprobe_is_a_coded_error(client: TestClient, clip: Path,
                                                monkeypatch: pytest.MonkeyPatch) -> None:
    def missing(_: Path) -> dict[str, Any]:
        raise FileNotFoundError("ffprobe")

    monkeypatch.setattr(server, "probe", missing)
    with clip.open("rb") as f:
        r = client.post("/api/projects", files={"file": ("clip.mp4", f, "video/mp4")}, data=OK)
    assert r.status_code == 503 and r.json()["error"]["code"] == "E_TOOL_MISSING"


def test_every_ui_label_has_an_arabic_string() -> None:
    """Caption styles, recipe titles, look presets, positions, every op note and reason exist in T.ar (H-0048)."""
    import re

    from src.look import BANDS, LOOK_PRESETS
    from src.presets import CAPTION_PRESETS

    js = (ROOT / "app" / "web" / "app.js").read_text(encoding="utf-8")
    ar = js[js.index("  ar: {"):]
    keys = set(re.findall(r'"([a-z_]+\.[A-Za-z0-9_]+)":', ar))
    ed = (ROOT / "app" / "web" / "editor.js").read_text(encoding="utf-8")  # H-0058: editor.js adds its own T.ar keys
    keys |= set(re.findall(r'"([a-z_]+\.[A-Za-z0-9_]+)":', ed[ed.index("Object.assign(T.ar"):]))
    need = {f"preset.{p}" for p in CAPTION_PRESETS} | {f"look.{p}" for p in LOOK_PRESETS}
    need |= {f"position.{b}" for b in [*BANDS, "auto"]} | {f"recipe.{r}" for r in recipe_ids()}
    need |= {f"why.{w}" for w in ("dark", "flat", "bright", "ok", "brighter", "warm", "cool", "pos_auto",
                                  "pos_manual")}
    need |= {f"note.{op}" for op in STUDIO_OPS} | {"note.auto_edit_pos", "tool.look", "look.before", "look.after"}
    assert need - keys == set()


def test_caption_animation_op_is_undoable_with_a_note(client: TestClient, clip: Path) -> None:  # H-0049
    pid = _upload(client, clip)

    def anim(a: Any) -> Any:
        return client.post(f"/api/projects/{pid}/ops", json={"op": "set_caption_animation", "params": {"animation": a}})

    r = anim("karaoke")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["project"]["summary"]["caption_animation"] == "karaoke"
    assert body["note"] == {"key": "note.set_caption_animation",
                            "vars": {"anim": "karaoke", "count": body["project"]["summary"]["captions"]}}
    assert _wait(client, body["job_id"])["status"] == "done"
    assert anim("pop").json()["project"]["summary"]["caption_animation"] == "pop"
    u = client.post(f"/api/projects/{pid}/undo").json()
    assert u["project"]["summary"]["caption_animation"] == "karaoke"
    u = client.post(f"/api/projects/{pid}/undo").json()
    assert u["project"]["summary"]["caption_animation"] == "none"
    for bad in ("bounce", "", 1, None, "Pop"):
        r = anim(bad)
        assert r.status_code == 400 and r.json()["error"]["code"] == "E_OP_PARAM", bad
