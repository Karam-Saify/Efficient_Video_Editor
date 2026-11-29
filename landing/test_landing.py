"""S-24 landing/ static checks: well-formed HTML, links resolve, no trackers, honest claims.

The page is plain HTML + CSS with no JavaScript and no build. These tests guard the properties that must hold on every
commit without a browser: tags balance, ids are unique, every in-page anchor and local file link resolves, nothing is
loaded from a third party, both languages are present with the right direction, the price is marked TBD, and the copy
names no competitor and promises no credits.
"""
from __future__ import annotations

import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

import pytest

LANDING = Path(__file__).resolve().parent
PAGES = sorted(LANDING.glob("*.html"))
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
# The waitlist form is the only allowed outbound link (Google Forms, ADR-0023 form tool TBD). Nothing else leaves.
ALLOWED_LINK_HOSTS = {"docs.google.com", "forms.gle"}
COMPETITORS = ["adkraft", "opusclip", "opus clip", "opus.pro", "descript", "capcut", "castmagic", "sonix", "heygen",
               "veed", "kapwing", "submagic", "canva"]
TRACKERS = ["google-analytics", "googletagmanager", "gtag(", "plausible", "fbq(", "facebook.net", "hotjar",
            "mixpanel", "segment.com", "clarity.ms", "document.cookie", "localstorage", "sessionstorage"]
# Claims that are NOT true today (docs/CAPABILITIES.md, STATE.md blockers). Present-tense use is forbidden.
FALSE_CLAIMS = ["auto-post", "music bed", "transitions", "b-roll", "face tracking", "credits"]


class _Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.errors: list[str] = []
        self.ids: list[str] = []
        self.refs: list[tuple[str, str, str]] = []  # (tag, attr, value)
        self.tags: list[tuple[str, dict[str, str | None]]] = []
        self.text: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append((tag, a))
        if a.get("id"):
            self.ids.append(a["id"])
        for attr in ("href", "src", "action", "srcset", "poster", "data"):
            if a.get(attr):
                self.refs.append((tag, attr, a[attr]))
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag in VOID:
            self.errors.append(f"end tag for void element </{tag}>")
        elif not self.stack or self.stack[-1] != tag:
            self.errors.append(f"</{tag}> closes <{self.stack[-1] if self.stack else 'nothing'}>")
        else:
            self.stack.pop()

    def handle_data(self, data):
        self.text.append(data)


def _parse(path: Path) -> _Page:
    p = _Page()
    p.feed(path.read_text(encoding="utf-8"))
    p.close()
    return p


def test_landing_exists_and_is_static():
    assert (LANDING / "index.html").is_file()
    assert (LANDING / "style.css").is_file()
    allowed = {".html", ".css", ".md", ".py"}
    files = [p for p in LANDING.iterdir() if p.is_file()]
    assert {p.suffix for p in files} <= allowed, "static files only: no JS, no images, no build output"


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_html_is_well_formed(page):
    src = page.read_text(encoding="utf-8")
    assert src.lstrip().lower().startswith("<!doctype html>")
    p = _parse(page)
    assert not p.errors, p.errors
    assert not p.stack, f"unclosed tags: {p.stack}"
    assert [t for t, _ in p.tags[:1]] == ["html"]
    html = p.tags[0][1]
    assert html.get("lang") and html.get("dir") in {"rtl", "ltr"}
    metas = [a for t, a in p.tags if t == "meta"]
    assert any(a.get("charset", "").lower() == "utf-8" for a in metas)
    assert any(a.get("name") == "viewport" for a in metas)
    assert sum(1 for t, _ in p.tags if t == "title") == 1
    assert sum(1 for t, _ in p.tags if t == "h1") >= 1


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_ids_unique_and_links_resolve(page):
    p = _parse(page)
    dupes = {i for i in p.ids if p.ids.count(i) > 1}
    assert not dupes, f"duplicate ids: {dupes}"
    for tag, attr, value in p.refs:
        u = urlparse(value)
        if u.scheme in {"http", "https"}:
            assert u.hostname in ALLOWED_LINK_HOSTS, f"{page.name}: <{tag} {attr}> to a third party: {value}"
            assert tag == "a", f"{page.name}: third-party resources may not load automatically: {value}"
        elif u.scheme in {"mailto", "tel", "javascript", "data"}:
            pytest.fail(f"{page.name}: scheme {u.scheme!r} not allowed: {value}")
        elif u.scheme:
            pytest.fail(f"{page.name}: unknown scheme: {value}")
        else:
            target = LANDING / u.path if u.path else page
            assert target.resolve().is_file(), f"{page.name}: broken local link {value}"
            assert LANDING in target.resolve().parents, f"{page.name}: link leaves landing/: {value}"
            if u.fragment:
                assert u.fragment in _parse(target).ids, f"{page.name}: anchor #{u.fragment} not found in {target.name}"


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_no_scripts_trackers_or_cookies(page):
    p = _parse(page)
    assert not [t for t, _ in p.tags if t in {"script", "iframe", "object", "embed", "img", "video", "audio"}]
    assert not [a for t, a in p.tags if t == "link" and a.get("rel") != "stylesheet"]
    assert not [a for t, a in p.tags if t == "form"], "no form posts from this page; waitlist is an external link"
    low = page.read_text(encoding="utf-8").lower() + (LANDING / "style.css").read_text(encoding="utf-8").lower()
    for needle in TRACKERS:
        assert needle not in low, f"tracker or storage hook {needle!r}"
    assert "@import" not in low and "url(" not in low, "CSS must not fetch anything (fonts, images)"


def test_both_languages_with_direction():
    p = _parse(LANDING / "index.html")
    sections = {a.get("lang"): a.get("dir") for t, a in p.tags if t == "section" and a.get("lang")}
    assert sections.get("ar") == "rtl"
    assert sections.get("en") == "ltr"
    text = " ".join(p.text)
    assert re.search(r"[؀-ۿ]{20,}", text.replace(" ", "")), "Arabic copy present"


def test_pricing_free_vs_pro_tbd_no_credits():
    p = _parse(LANDING / "index.html")
    text = " ".join(p.text)
    plans = [a for t, a in p.tags if "plan" in (a.get("class") or "").split()]
    assert len(plans) == 4, "Free + Pro in each language"
    assert text.count("TBD") >= 2, "the Pro price is a placeholder, clearly marked TBD in both languages"
    assert not re.search(r"[$€£]\s?\d|\d\s?(usd|\$)", text.lower()), "no real price on the page"


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_no_competitor_names_or_untrue_claims(page):
    text = " ".join(_parse(page).text).lower()
    for name in COMPETITORS:
        assert name not in text, f"competitor named: {name}"
    today = text.split("not built yet")[0] if "not built yet" in text else text
    for claim in FALSE_CLAIMS:
        assert claim not in today.split("planned")[0], f"claim not true today: {claim}"


def test_privacy_note_matches_consent_kit():
    text = " ".join(_parse(LANDING / "index.html").text)
    for needle in ("90", "DELETE", "no cookies", "never the full video", "احذف", "90 يومًا"):
        assert needle in text, f"privacy note missing {needle!r} (CONSENT_KIT CK-v0.1 / FAKE_DOOR_COPY consent line)"
    ids = _parse(LANDING / "index.html").ids
    assert {"privacy-ar", "privacy-en", "waitlist-ar", "waitlist-en"} <= set(ids)
