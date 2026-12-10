"""H-0050: Studio access token (header / bearer / ?t= link -> HttpOnly cookie) and per-client rate limits."""
from __future__ import annotations

import os
import stat
import uuid
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402

from app import auth, server  # noqa: E402
from src.common import ROOT  # noqa: E402

TOKEN = "s3cret-token-for-tests"


@pytest.fixture()
def data(monkeypatch: pytest.MonkeyPatch):  # noqa: ANN201
    d = ROOT / "studio_data" / f"_test-{uuid.uuid4().hex[:8]}"
    monkeypatch.setenv("STUDIO_DATA", str(d))
    monkeypatch.setenv("STUDIO_TOKEN", TOKEN)
    yield d
    import shutil
    shutil.rmtree(d, ignore_errors=True)


def _app(limits: dict[str, tuple[int, int]] | None = None) -> TestClient:
    return TestClient(server.create_app(limits), follow_redirects=False)


def test_api_needs_the_token_but_the_page_does_not(data: Path) -> None:
    c = _app()
    assert c.get("/").status_code == 200
    for path in ("/api/jobs/j1", "/api/projects/000000000000-en"):
        r = c.get(path)
        assert r.status_code == 401 and r.json()["error"]["code"] == "E_AUTH", path
        assert c.get(path, headers={"X-Studio-Token": TOKEN + "x"}).status_code == 401
        assert c.get(path, headers={"X-Studio-Token": TOKEN}).status_code == 404  # authorized; no such job
        assert c.get(path, headers={"Authorization": f"Bearer {TOKEN}"}).status_code == 404


def test_upload_without_token_is_refused_before_the_body_is_read(data: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(server.Studio, "create", lambda *a: pytest.fail("must not reach the handler"))
    r = _app().post("/api/projects", files={"file": ("a.mp4", b"\0" * 1000, "video/mp4")})
    assert r.status_code == 401 and r.json()["error"]["code"] == "E_AUTH"
    assert not (data / "incoming").exists() or not list((data / "incoming").iterdir())


def test_link_sets_an_httponly_cookie_and_strips_the_token_from_the_url(data: Path) -> None:
    c = _app()
    r = c.get(f"/?t={TOKEN}&x=1")
    assert r.status_code == 303 and r.headers["location"] == "/?x=1"
    sc = r.headers["set-cookie"]
    assert sc.startswith(f"{auth.COOKIE}={TOKEN};") and "HttpOnly" in sc and "SameSite=Strict" in sc
    assert TOKEN not in r.headers["location"]
    c.cookies.set(auth.COOKIE, TOKEN)
    assert c.get("/api/jobs/j1").status_code == 404  # the cookie alone authorizes
    bad = _app().get("/?t=wrong")
    assert bad.status_code == 401 and auth.COOKIE not in bad.headers.get("set-cookie", "")


def test_token_comparison_is_constant_time(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple[bytes, bytes]] = []
    real = auth.hmac.compare_digest
    monkeypatch.setattr(auth.hmac, "compare_digest", lambda a, b: calls.append((a, b)) or real(a, b))
    g = auth.Guard(None, TOKEN, auth.RateLimiter())
    assert g.authorized({auth.HEADER: TOKEN.encode()}) and not g.authorized({auth.HEADER: b"nope"})
    assert calls and all(b == TOKEN.encode() for _, b in calls)


def test_token_is_generated_once_stored_0600_and_reused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("STUDIO_TOKEN", raising=False)
    tok, created = auth.load_token(tmp_path)
    assert created and len(tok) >= 40
    assert stat.S_IMODE(os.stat(tmp_path / "token").st_mode) == 0o600
    assert auth.load_token(tmp_path) == (tok, False)
    monkeypatch.setenv("STUDIO_TOKEN", "from-env")
    assert auth.load_token(tmp_path) == ("from-env", False)


def test_studio_data_is_git_ignored() -> None:
    assert "studio_data/" in (ROOT / ".gitignore").read_text().splitlines()


def test_general_limit_answers_429_with_retry_after(data: Path) -> None:
    c = _app({**auth.LIMITS, "general": (3, 60)})
    h = {"X-Studio-Token": TOKEN}
    codes = [c.get("/api/projects/000000000000-en", headers=h).status_code for _ in range(4)]
    assert codes == [404, 404, 404, 429]
    r = c.get("/api/projects/000000000000-en", headers=h)
    assert r.json()["error"]["code"] == "E_RATE" and int(r.headers["retry-after"]) >= 1
    assert c.get("/api/jobs/j1", headers=h).status_code == 404  # job polls use the looser read bucket


def test_upload_and_export_buckets(data: Path) -> None:
    c = _app({**auth.LIMITS, "upload": (2, 3600), "export": (1, 3600)})
    h = {"X-Studio-Token": TOKEN}
    up = [c.post("/api/projects", files={"file": ("a.mp4", b"", "video/mp4")}, headers=h).status_code
          for _ in range(3)]
    assert up[:2] != [429, 429] and up[2] == 429
    ex = [c.post("/api/projects/000000000000-en/export", headers=h).status_code for _ in range(2)]
    assert ex == [404, 429]


def test_failed_sign_ins_are_rate_limited(data: Path) -> None:
    c = _app({**auth.LIMITS, "auth": (2, 60)})
    codes = [c.get("/api/jobs/j1", headers={"X-Studio-Token": "guess"}).status_code for _ in range(3)]
    assert codes == [401, 401, 429]


def test_sliding_window_frees_a_slot_after_the_window() -> None:
    now = [0.0]
    rl = auth.RateLimiter({"general": (2, 60)}, clock=lambda: now[0])
    assert [rl.hit("a", "general") for _ in range(3)] == [0, 0, 60]
    assert rl.hit("b", "general") == 0  # per client
    now[0] = 60.0
    assert rl.hit("a", "general") == 0


@pytest.mark.parametrize(("method", "path", "want"), [
    ("POST", "/api/projects", "upload"), ("POST", "/api/projects/p/export", "export"),
    ("GET", "/api/jobs/j3", "read"), ("GET", "/api/projects/p/files/preview/a.mp4", "read"),
    ("POST", "/api/projects/p/ops", "general"), ("GET", "/", None), ("GET", "/static/app.js", None)])
def test_bucket_of_each_route(method: str, path: str, want: str | None) -> None:
    assert auth.bucket(method, path) == want
