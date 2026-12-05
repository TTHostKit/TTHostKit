"""The website builds, every link inside it leads somewhere, and the search index points at real answers."""
from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def builder(tmp_path_factory):
    spec = importlib.util.spec_from_file_location("build_site_for_test", ROOT / "scripts" / "build_site.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = tmp_path_factory.mktemp("site")
    mod.OUT = out / "site"
    mod.main()
    return mod


@pytest.fixture(scope="module")
def site(builder):
    return builder.OUT


def pages(site: Path) -> dict[str, str]:
    return {p.name: p.read_text(encoding="utf-8") for p in site.glob("*.html")}


def anchors(html: str) -> set[str]:
    return set(re.findall(r'\bid="([^"]+)"', html))


def test_every_link_inside_the_site_leads_somewhere(site):
    all_pages = pages(site)
    ids = {name: anchors(html) for name, html in all_pages.items()}
    missing = []
    for name, html in all_pages.items():
        for href in re.findall(r'href="([^"]+)"', html):
            if re.match(r"^(https?:|mailto:|data:)", href):
                continue
            target, _, frag = href.partition("#")
            page = target or name
            if not (site / page).is_file():
                missing.append(f"{name}: {href} (no such file)")
            elif frag and page.endswith(".html") and frag not in ids.get(page, set()):
                missing.append(f"{name}: {href} (no such heading)")
        for src in re.findall(r'\bsrc="([^"]+)"', html):
            if not re.match(r"^(https?:|data:)", src) and not (site / src).is_file():
                missing.append(f"{name}: {src} (no such file)")
    assert not missing, "\n".join(missing[:40])


def test_the_only_script_is_the_help_search_and_nothing_comes_from_another_site(site):
    for name, html in pages(site).items():
        scripts = re.findall(r"<script\b[^>]*>", html)
        assert all('src="search.js"' in s for s in scripts), (name, scripts)
        assert not re.search(r"<script\b[^>]*>\s*\S", html.replace('<script src="search.js" defer></script>', "")), name   # no inline script
        loaded = re.findall(r'<(?:script|img|source|video|iframe)\b[^>]*?src="(https?://[^"]+)"', html)
        loaded += re.findall(r'<link\b(?=[^>]*rel="(?:stylesheet|icon|preload|preconnect)")[^>]*?href="(https?://[^"]+)"', html)
        assert not loaded, f"{name} loads {loaded} from another site"
    js = (site / "search.js").read_text(encoding="utf-8")
    assert "fetch(\"search.json\")" in js and not re.search(r"https?://", js)      # it only ever asks this site for its own index
    assert not re.search(r"document.cookie|localStorage|sessionStorage|sendBeacon|XMLHttpRequest", js)


def test_the_search_index_points_at_real_headings(site):
    all_pages = pages(site)
    ids = {name: anchors(html) for name, html in all_pages.items()}
    index = json.loads((site / "search.json").read_text(encoding="utf-8"))
    assert len(index) > 150 and {e["p"] for e in index} == {"help.html", "guide.html", "phone.html", "troubleshooting.html", "settings.html"}
    for e in index:
        assert e["a"] in ids[e["p"]], e
        assert e["t"] and e["x"] == e["x"].lower()
    text = " ".join(e["x"] for e in index)
    for word in ("pair", "firewall", "record", "update", "ntfy", "tray"):
        assert word in text, word


def test_help_pages_have_a_search_box_and_a_contents_list_and_others_do_not(site):
    all_pages = pages(site)
    for name in ("help.html", "guide.html", "phone.html", "troubleshooting.html", "settings.html"):
        html = all_pages[name]
        assert 'class="docsearch"' in html and html.split('class="docsearch"')[1].split(">")[0].endswith(" hidden"), name   # hidden until the script runs (the whole tag: its translated words made it longer than a fixed look-ahead)
        assert 'class="toc" id="top"' in html and 'href="#top"' in html, name
    for name in ("index.html", "download.html", "privacy.html"):
        assert "docsearch" not in all_pages[name] and "<script" not in all_pages[name], name


def test_the_privacy_page_says_what_the_site_really_does(site):
    html = pages(site)["privacy.html"]
    assert "no trackers or cookies" in html and "only script is the search box" in html


def test_a_picture_a_document_names_before_it_exists_is_left_out_and_counted(builder, site):
    """A document may name a screenshot that has not been taken yet: the page is built without it, the build says
    so, and nothing on the site points at a file that is not there. A picture of the hand-written pages must exist."""
    named = set()
    for doc in builder.DOCS:
        named |= set(re.findall(r"images/([a-z0-9_]+\.png)", (ROOT / "docs" / doc).read_text(encoding="utf-8")))
    absent = sorted(n for n in named if not (ROOT / "docs" / "images" / n).is_file())
    assert sorted(builder.MISSING) == absent
    html = " ".join(pages(site).values())
    for n in absent:
        assert n.replace(".png", ".webp") not in html, n
    for n in set(builder.EXTRA_IMAGES) | {f[5] for f in builder.FEATURES}:
        assert (site / "img" / n.replace(".png", ".webp")).is_file(), n


def test_the_home_page_speaks_to_hosts_helpers_and_families_and_the_privacy_page_is_complete(site):
    all_pages = pages(site)
    home = all_pages["index.html"]
    for words in ("If you go live yourself", "If you help someone who goes live", "If you record friends and family"):
        assert words in home, words
    assert "Five browser sources" in all_pages["obs-overlays.html"] and "Three browser sources" not in " ".join(all_pages.values())
    privacy = all_pages["privacy.html"]
    for words in ("Discord or Telegram", "off by default", "Move to another PC", "Erase this person", "signed with the project"):
        assert words in privacy, words
