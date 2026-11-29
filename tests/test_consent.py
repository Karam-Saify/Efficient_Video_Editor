"""H-0050: upload consent. The server refuses an upload without consent=true and keeps a timestamped record."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402

from app import consent, server  # noqa: E402
from tests.test_app import _wait, client, clip  # noqa: E402, F401  (fixtures)

WEB = Path(server.__file__).resolve().parent / "web"


@pytest.mark.parametrize("value", [None, "", "false", "no", "1", "yes"])
def test_upload_without_consent_is_refused_and_nothing_is_stored(client: TestClient, clip: Path,  # noqa: F811
                                                                 monkeypatch: pytest.MonkeyPatch,
                                                                 value: str | None) -> None:
    monkeypatch.setattr(server, "run_ingest", lambda *a: pytest.fail("ingest must not run"))
    data = {"spoken_language": "en"} | ({} if value is None else {"consent": value})
    r = client.post("/api/projects", files={"file": ("a.mp4", clip.read_bytes(), "video/mp4")}, data=data)
    assert r.status_code == 400 and r.json()["error"]["code"] == "E_CONSENT", r.text
    root = server.data_root()
    assert not list(root.glob("incoming/*.part")) and not list(root.glob("projects/*"))
    assert not (root / "consent.jsonl").exists()


def test_consent_record_is_stored_with_a_timestamp(client: TestClient, clip: Path) -> None:  # noqa: F811
    r = client.post("/api/projects", files={"file": ("my clip.mp4", clip.read_bytes(), "video/mp4")},
                    data={"spoken_language": "en", "ui_language": "ar", "consent": "true"})
    assert r.status_code == 200, r.text
    _wait(client, r.json()["job_id"])
    pid = r.json()["project_id"]
    rec = json.loads((server.data_root() / "projects" / pid / "project.json").read_text())["consent"]
    assert rec["given"] is True and rec["version"] == consent.VERSION and rec["shown_language"] == "ar"
    assert rec["statement"] == consent.STATEMENT and rec["filename"] == "my clip.mp4"
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", rec["at"])
    log = [json.loads(x) for x in (server.data_root() / "consent.jsonl").read_text().splitlines()]
    assert log == [{"project": pid, **rec}]


def test_record_is_utc_and_deterministic_for_a_fixed_clock() -> None:
    assert consent.record("en", "/x/y.mp4", now=0)["at"] == "1970-01-01T00:00:00Z"
    assert consent.record("en", "/x/y.mp4", now=0)["filename"] == "y.mp4"


def test_ui_has_the_checkbox_in_english_and_arabic_and_sends_it() -> None:
    html, js = (WEB / "index.html").read_text(encoding="utf-8"), (WEB / "app.js").read_text(encoding="utf-8")
    assert 'id="consent" type="checkbox"' in html and 'data-t="start.consent"' in html
    for text in consent.STATEMENT.values():
        assert f'"start.consent": "{text}"' in js
    assert 'fd.append("consent"' in js and '!$("consent").checked' in js
