"""Newest first, everywhere (Andrew, 23 and 30 Dec 2026): the latest match is on top of every MatchIQ list, in every language."""
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = [p for lang in ("", "fr/", "sw/", "pt/", "hr/") for p in (f"{lang}index.html", f"{lang}3d/index.html") if (ROOT / p).exists()]
CARD = re.compile(r'<a class="card[^"]*" href="[^"]*matches/(\d{4}-\d\d-\d\d)-')


def test_pages_found():
    assert "index.html" in PAGES and "hr/index.html" in PAGES


@pytest.mark.parametrize("page", PAGES)
def test_latest_match_on_top(page):
    days = CARD.findall((ROOT / page).read_text(encoding="utf-8"))
    assert len(days) > 1, f"{page}: no dated match cards found"
    assert days == sorted(days, reverse=True), f"{page}: not newest first: {days}"


@pytest.mark.parametrize("lang", ["", "fr/", "sw/", "pt/", "hr/"])
def test_every_match_is_listed(lang):
    listed = set(CARD.findall((ROOT / f"{lang}index.html").read_text(encoding="utf-8")))
    folders = {p.name[:10] for p in (ROOT / "matches").iterdir() if re.match(r"\d{4}-\d\d-\d\d-", p.name)}
    assert folders <= listed, f"{lang}index.html misses {folders - listed}"
