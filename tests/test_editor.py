"""H-0050: caption editor (op edit_caption), schema field captions[].human_verified, captions endpoint, undo."""
from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402

from app import editor, server  # noqa: E402
from app.tools import STUDIO_OPS, check_params  # noqa: E402
from src.common import ROOT  # noqa: E402
from src.edit.ops import EditContext, OpError  # noqa: E402
from src.validate import validate  # noqa: E402
from tests.test_app import _upload, _wait, client, clip  # noqa: E402, F401  (fixtures)

FIX = ROOT / "tests" / "fixtures" / "timelines"
HV = FIX / "human_verified"
CTX = EditContext(words=(), source_id="srcA", base_dir=ROOT)


def _tl() -> dict[str, Any]:
    """v3: 6000 ms, 30 fps; t1 [0,1800) rtl, t2 [1800,4000) rtl, t3 [4000,6000) ltr."""
    return json.loads((FIX / "valid" / "v3_captions_rtl_ltr.json").read_text(encoding="utf-8"))


# ---- schema: captions[].human_verified ----------------------------------------------------------------------------
def test_human_verified_fixture_counts() -> None:
    assert len(list((HV / "valid").glob("*.json"))) >= 5 and len(list((HV / "invalid").glob("*.json"))) >= 5


@pytest.mark.parametrize("path", sorted((HV / "valid").glob("*.json")), ids=lambda p: p.name)
def test_human_verified_valid_fixture_passes(path: Path) -> None:
    assert validate(json.loads(path.read_text(encoding="utf-8")), base_dir=ROOT) == []


@pytest.mark.parametrize("path", sorted((HV / "invalid").glob("*.json")), ids=lambda p: p.name)
def test_human_verified_must_be_a_boolean(path: Path) -> None:
    issues = validate(json.loads(path.read_text(encoding="utf-8")), base_dir=ROOT)
    assert [(i.code, i.path) for i in issues] == [("E_SCHEMA", "/tracks/captions/1/human_verified")]


# ---- op -----------------------------------------------------------------------------------------------------------
def test_edit_text_marks_human_verified_recomputes_dir_and_touches_nothing_else() -> None:
    before = _tl()
    after = editor.edit_caption(before, CTX, "t3", "  رابط   في البايو ", 4000, 6000)
    c = after["tracks"]["captions"][2]
    assert c == {"id": "t3", "text": "رابط في البايو", "start_ms": 4000, "end_ms": 6000, "dir": "rtl",
                 "human_verified": True}
    rest = copy.deepcopy(after)
    rest["tracks"]["captions"][2] = before["tracks"]["captions"][2]
    assert rest == before and before == _tl()  # pure: the input is not mutated, only that caption changed
    assert validate(after, base_dir=ROOT) == []


def test_times_are_frame_snapped_by_code() -> None:
    out = editor.edit_caption(_tl(), CTX, "t2", "وين بتلاقيه؟", 1851, 3017)
    c = out["tracks"]["captions"][1]
    assert (c["start_ms"], c["end_ms"]) == (1866, 3033)  # 30 fps grid: k*1000//30
    assert all(editor.snap(ms, 30) == ms for ms in (c["start_ms"], c["end_ms"]))


@pytest.mark.parametrize(("cid", "s", "e", "code"), [
    ("t2", 1700, 3000, "E_CAPTION_OVERLAP"),   # starts inside t1
    ("t2", 1800, 4100, "E_CAPTION_OVERLAP"),   # ends inside t3
    ("t3", 4000, 6500, "E_CAPTION_BOUNDS"),    # after the end of the video
    ("t1", 900, 900, "E_CAPTION_SHORT"),
    ("t1", 1000, 1010, "E_CAPTION_SHORT"),     # both snap to the same frame
    ("tX", 0, 100, "E_OP_PARAM"),
])
def test_timing_is_bounded_by_code(cid: str, s: int, e: int, code: str) -> None:
    with pytest.raises(OpError) as ei:
        editor.edit_caption(_tl(), CTX, cid, "x", s, e)
    assert ei.value.code == code


@pytest.mark.parametrize("text", ["", "   ", "a{\\b1}b", "line\x07", "x" * 121])
def test_bad_text_is_refused(text: str) -> None:
    with pytest.raises(OpError) as ei:
        editor.edit_caption(_tl(), CTX, "t1", text, 0, 1800)
    assert ei.value.code == "E_OP_PARAM"


def test_unchanged_verified_caption_is_nothing_but_first_check_counts() -> None:
    once = editor.edit_caption(_tl(), CTX, "t1", "السعر الحقيقي؟", 0, 1800)  # same text: the human checked it
    assert once["tracks"]["captions"][0]["human_verified"] is True
    with pytest.raises(OpError) as ei:
        editor.edit_caption(once, CTX, "t1", "السعر الحقيقي؟", 0, 1800)
    assert ei.value.code == "E_OP_NOTHING"


def test_off_grid_neighbour_edge_is_kept_not_crossed() -> None:
    tl = _tl()
    tl["tracks"]["captions"][0]["end_ms"] = 1805  # an ASR edge, not on the 30 fps grid
    out = editor.edit_caption(tl, CTX, "t2", "وين", 1805, 4000)
    assert out["tracks"]["captions"][1]["start_ms"] == 1805  # nearest frame (1800) would overlap t1: pinned
    assert validate(out, base_dir=ROOT) == []


def test_params_are_type_checked() -> None:
    ok = {"caption_id": "t1", "text": "x", "start_ms": 0, "end_ms": 100}
    assert check_params("edit_caption", ok) == ok
    for bad in ({**ok, "start_ms": 1.5}, {**ok, "end_ms": "100"}, {**ok, "text": 3}, {**ok, "extra": 1},
                {k: v for k, v in ok.items() if k != "text"}, {**ok, "end_ms": 60_001}):
        with pytest.raises(OpError):
            check_params("edit_caption", bad)
    assert STUDIO_OPS["edit_caption"]["fn"] is editor.edit_caption


# ---- HTTP: endpoint, op, undo, no re-transcription ------------------------------------------------------------------
def test_caption_edit_flow_is_undoable_and_never_retranscribes(client: TestClient, clip: Path,  # noqa: F811
                                                              monkeypatch: pytest.MonkeyPatch) -> None:
    pid = _upload(client, clip)
    words_before = (server.data_root() / "projects" / pid / "words.json").read_bytes()
    monkeypatch.setattr(server, "run_ingest", lambda *a: pytest.fail("an edit must never re-transcribe"))
    view = client.get(f"/api/projects/{pid}/captions").json()
    assert view["fps"] == 30 and view["captions"]
    c0, c1 = view["captions"][0], view["captions"][1]
    assert c0["min_start_ms"] == 0 and c0["max_end_ms"] == c1["start_ms"] and c0["human_verified"] is False
    _, tl_before = client.studio.hist(pid).head()

    r = client.post(f"/api/projects/{pid}/ops", json={"op": "edit_caption", "params": {
        "caption_id": c0["id"], "text": "مرحبا يا world", "start_ms": c0["start_ms"] + 7, "end_ms": c0["end_ms"]}})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["note"]["key"] == "note.edit_caption" and body["note"]["vars"]["text"] == "مرحبا يا world"
    _wait(client, body["job_id"])  # the preview re-render (FFmpeg + libass), no ASR
    _, tl = client.studio.hist(pid).head()
    new = tl["tracks"]["captions"][0]
    assert new["human_verified"] is True and new["dir"] == "rtl" and new["start_ms"] % 1 == 0
    assert editor.snap(new["start_ms"], 30) == new["start_ms"]
    assert {k: v for k, v in tl.items() if k != "tracks"} == {k: v for k, v in tl_before.items() if k != "tracks"}
    assert tl["tracks"]["video"] == tl_before["tracks"]["video"]
    assert tl["tracks"]["captions"][1:] == tl_before["tracks"]["captions"][1:]
    assert (server.data_root() / "projects" / pid / "words.json").read_bytes() == words_before
    assert client.get(f"/api/projects/{pid}/captions").json()["captions"][0]["human_verified"] is True

    r = client.post(f"/api/projects/{pid}/ops", json={"op": "edit_caption", "params": {
        "caption_id": c1["id"], "text": "x", "start_ms": c0["start_ms"], "end_ms": c1["end_ms"]}})
    assert r.status_code == 400 and r.json()["error"]["code"] == "E_CAPTION_OVERLAP"

    u = client.post(f"/api/projects/{pid}/undo").json()
    assert u["note"]["vars"]["what"]["key"] == "note.edit_caption"
    assert client.studio.hist(pid).head()[1] == tl_before
    assert client.get(f"/api/projects/{pid}/captions").json()["captions"][0]["text"] == c0["text"]
    client.post(f"/api/projects/{pid}/redo")
    assert client.studio.hist(pid).head()[1] == tl


def test_ui_has_the_editor_with_rtl_inputs() -> None:
    web = Path(server.__file__).resolve().parent / "web"
    html, js = (web / "index.html").read_text(encoding="utf-8"), (web / "editor.js").read_text(encoding="utf-8")
    assert 'data-tool="caption_edit"' in html and html.index("app.js") < html.index("editor.js")
    assert 'text.dir = "auto"' in js and 'el.dir = "ltr"' in js and '"edit_caption"' in js
    assert '"tool.caption_edit": "تعديل الترجمة"' in js


def test_auto_edit_keeps_or_reports_every_human_verified_caption(client: TestClient,  # noqa: F811
                                                              clip: Path) -> None:  # noqa: F811
    """H-0058 / STATE R3: after a cut, every caption a person checked is still there (same id + text) or the op's
    note carries a `warn` listing it; never a silent loss."""
    pid = _upload(client, clip)
    view = client.get(f"/api/projects/{pid}/captions").json()
    for c in view["captions"][:3]:
        r = client.post(f"/api/projects/{pid}/ops", json={"op": "edit_caption", "params": {
            "caption_id": c["id"], "text": c["text"] + "!", "start_ms": c["start_ms"],
            "end_ms": c["end_ms"]}})
        assert r.status_code == 200, r.text
    _, before = client.studio.hist(pid).head()
    r = client.post(f"/api/projects/{pid}/ops", json={"op": "auto_edit", "params": {}})
    if r.status_code != 200:
        pytest.skip(f"auto_edit had nothing to cut on the fixture clip: {r.text}")
    note = r.json()["note"]
    _, after = client.studio.hist(pid).head()
    now = {(c["id"], c["text"]) for c in after["tracks"]["captions"] if c.get("human_verified")}
    warned = {x["id"] for x in (note.get("warn") or {}).get("vars", {}).get("lost", [])}
    for c in before["tracks"]["captions"]:
        if c.get("human_verified"):
            assert (c["id"], c["text"]) in now or c["id"] in warned, c
    if warned:
        assert note["warn"]["key"] == "warn.verified_removed" and note["warn"]["vars"]["count"] == len(warned)


def test_lost_verified_note_shape() -> None:
    from app.server import verified_warning

    tl0 = _tl()
    tl0["tracks"]["captions"][0]["human_verified"] = True
    tl1 = copy.deepcopy(tl0)
    tl1["tracks"]["captions"][0]["human_verified"] = False
    w = verified_warning(tl0, tl1)
    assert w == {"key": "warn.verified_removed", "vars": {"count": 1, "lost": [
        {"id": tl0["tracks"]["captions"][0]["id"], "text": tl0["tracks"]["captions"][0]["text"]}]}}
    assert verified_warning(tl0, tl0) is None
