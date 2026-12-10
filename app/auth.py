"""Studio access token + per-client rate limit (H-0050, ADR-0029 Step 2b).

Token: env STUDIO_TOKEN, else `<studio_data>/token` (created on first start with 0600, printed once by the server).
Every `/api/...` request needs it, as `X-Studio-Token: <token>` (or `Authorization: Bearer <token>`) or the
HttpOnly cookie `studio_token`. `GET /?t=<token>` (the link printed at start) sets that cookie and redirects to `/`
so the token leaves the address bar and history. Tokens are compared with `hmac.compare_digest` (constant time).

Rate limit (sliding window per client IP, in memory, one process): `general` for every /api call except job polls
and media reads (`read`, looser: the UI polls a job every 0.4 s and <video> issues range requests), plus `upload`
(POST /api/projects) and `export` (POST .../export). Failed token checks have their own `auth` bucket, so guessing
is slow. Over a limit -> 429 `E_RATE` with `Retry-After`. Missing/wrong token -> 401 `E_AUTH`.
"""
from __future__ import annotations

import hmac
import json
import os
import re
import secrets
import threading
import time
from collections import deque
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlencode

COOKIE = "studio_token"
HEADER = b"x-studio-token"
# bucket -> (max requests, window seconds)
LIMITS: dict[str, tuple[int, int]] = {"general": (60, 60), "read": (600, 60), "upload": (5, 3600),
                                      "export": (10, 3600), "auth": (20, 60)}
_EXPORT = re.compile(r"^/api/projects/[^/]+/export$")
_READ = re.compile(r"^/api/(jobs/[^/]+|projects/[^/]+/files/.+)$")


def load_token(root: Path) -> tuple[str, bool]:
    """(token, created_now). STUDIO_TOKEN wins; else the stored token; else a new 32-byte url-safe token."""
    env = os.environ.get("STUDIO_TOKEN", "").strip()
    if env:
        return env, False
    p = root / "token"
    if p.is_file() and (tok := p.read_text(encoding="utf-8").strip()):
        return tok, False
    root.mkdir(parents=True, exist_ok=True)
    tok = secrets.token_urlsafe(32)
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(tok + "\n")
    return tok, True


def bucket(method: str, path: str) -> str | None:
    """The rate bucket of a request, or None when it is not an API call (the page and /static are open)."""
    if not path.startswith("/api/"):
        return None
    if method == "POST" and path == "/api/projects":
        return "upload"
    if method == "POST" and _EXPORT.match(path):
        return "export"
    if method in ("GET", "HEAD") and _READ.match(path):
        return "read"
    return "general"


class RateLimiter:
    def __init__(self, limits: dict[str, tuple[int, int]] | None = None,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self.limits = dict(limits or LIMITS)
        self.clock = clock
        self._hits: dict[tuple[str, str], deque[float]] = {}
        self._lock = threading.Lock()

    def hit(self, client: str, name: str) -> int:
        """Record one request; 0 if allowed, else the seconds until the oldest hit leaves the window."""
        cap, window = self.limits[name]
        now = self.clock()
        with self._lock:
            q = self._hits.setdefault((client, name), deque())
            while q and q[0] <= now - window:
                q.popleft()
            if len(q) >= cap:
                return max(1, int(q[0] + window - now + 0.999))
            q.append(now)
            return 0


def _err(status: int, code: str, detail: str, headers: list[tuple[bytes, bytes]] | None = None
         ) -> tuple[int, list[tuple[bytes, bytes]], bytes]:
    body = json.dumps({"error": {"code": code, "message_key": f"error.{code}", "detail": detail}}).encode()
    return status, [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode()),
                    *(headers or [])], body


class Guard:
    """Pure ASGI middleware (outermost): token check + rate limit before any body is read."""

    def __init__(self, app: Any, token: str, limiter: RateLimiter, secure_cookie: bool = False) -> None:
        self.app, self.token, self.limiter, self.secure = app, token.encode(), limiter, secure_cookie

    def _ok(self, candidate: str | bytes | None) -> bool:
        if not candidate:
            return False
        c = candidate.encode() if isinstance(candidate, str) else candidate
        return hmac.compare_digest(c, self.token)

    @staticmethod
    def _cookie(headers: dict[bytes, bytes]) -> str | None:
        for part in headers.get(b"cookie", b"").decode("latin-1").split(";"):
            k, _, v = part.strip().partition("=")
            if k == COOKIE:
                return v
        return None

    def authorized(self, headers: dict[bytes, bytes]) -> bool:
        auth = headers.get(b"authorization", b"")
        bearer = auth[7:] if auth[:7].lower() == b"bearer " else None
        # evaluate all three so the time taken does not depend on which one is present
        oks = [self._ok(headers.get(HEADER)), self._ok(bearer), self._ok(self._cookie(headers))]
        return any(oks)

    async def __call__(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        method, path = scope["method"], scope["path"]
        headers = dict(scope.get("headers") or [])
        client = (scope.get("client") or ("?", 0))[0]
        query = parse_qs(scope.get("query_string", b"").decode("latin-1"))
        if method == "GET" and "t" in query and not path.startswith("/api/"):
            await self._link(scope, send, client, path, query)
            return
        name = bucket(method, path)
        if name is None:
            await self.app(scope, receive, send)
            return
        if not self.authorized(headers):
            wait = self.limiter.hit(client, "auth")
            if wait:
                await self._send(send, *_err(429, "E_RATE", f"too many failed sign-ins; retry in {wait} s",
                                             [(b"retry-after", str(wait).encode())]))
                return
            await self._send(send, *_err(401, "E_AUTH", "open the Studio link with ?t=<token> or send the "
                                         "X-Studio-Token header"))
            return
        for b in dict.fromkeys(("general" if name != "read" else "read", name)):
            wait = self.limiter.hit(client, b)
            if wait:
                await self._send(send, *_err(429, "E_RATE", f"rate limit '{b}' reached; retry in {wait} s",
                                             [(b"retry-after", str(wait).encode())]))
                return
        await self.app(scope, receive, send)

    async def _link(self, scope: dict[str, Any], send: Any, client: str, path: str,
                    query: dict[str, list[str]]) -> None:
        """?t=<token>: set the HttpOnly cookie and redirect to the same page without `t`."""
        if not self._ok(query["t"][0]):
            wait = self.limiter.hit(client, "auth")
            if wait:
                await self._send(send, *_err(429, "E_RATE", f"too many failed sign-ins; retry in {wait} s",
                                             [(b"retry-after", str(wait).encode())]))
                return
            await self._send(send, *_err(401, "E_AUTH", "the link token is wrong"))
            return
        rest = urlencode({k: v for k, v in query.items() if k != "t"}, doseq=True)
        loc = path + (f"?{rest}" if rest else "")
        cookie = f"{COOKIE}={self.token.decode()}; HttpOnly; SameSite=Strict; Path=/; Max-Age=2592000"
        if self.secure:
            cookie += "; Secure"
        await self._send(send, 303, [(b"location", loc.encode()), (b"set-cookie", cookie.encode()),
                                     (b"cache-control", b"no-store"), (b"content-length", b"0")], b"")

    @staticmethod
    async def _send(send: Any, status: int, headers: list[tuple[bytes, bytes]], body: bytes) -> None:
        await send({"type": "http.response.start", "status": status, "headers": headers})
        await send({"type": "http.response.body", "body": body})
