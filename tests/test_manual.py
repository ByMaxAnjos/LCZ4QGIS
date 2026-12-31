"""The standalone manual must stay complete, self-contained and in sync with its sources."""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANUAL = ROOT / "manual"
sys.path.insert(0, str(MANUAL))
sys.path.insert(0, str(ROOT / "lcz4qgis"))

import build as manual_build  # noqa: E402
import data as manual_data  # noqa: E402
import reference  # noqa: E402
import specs  # noqa: E402

FUNCS = [s["func"] for s in specs.SPECS]


class _Anchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.hrefs = []
        self.srcs = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if "href" in attrs:
            self.hrefs.append(attrs["href"])
        if "src" in attrs:
            self.srcs.append(attrs["src"])


def _parse():
    html = (MANUAL / "index.html").read_text(encoding="utf-8")
    parser = _Anchors()
    parser.feed(html)
    return html, parser


def test_manual_files_exist():
    for name in ("index.html", "LCZ4QGIS-Manual.pdf", "styles.css", "manual.js", "build.py",
                 "assets/lcz.svg", "assets/settings-light.png", "assets/help-panel.png",
                 "assets/figure-viewer.png"):
        path = MANUAL / name
        assert path.exists() and path.stat().st_size > 0, name
    pdf = (MANUAL / "LCZ4QGIS-Manual.pdf").read_bytes()
    assert pdf[:5] == b"%PDF-"
    assert len(pdf) > 1_000_000


def test_html_is_generated_from_current_sources():
    assert (MANUAL / "index.html").read_text(encoding="utf-8") == manual_build.build_html(), \
        "run python3 manual/build.py"


def test_manual_covers_every_tool():
    html, parser = _parse()
    assert set(reference.REF) == set(FUNCS)
    assert len(manual_data.LCZ_CLASSES) == 17
    assert len(manual_data.PARAM_FAMILIES) == 12
    for func in FUNCS:
        assert ('id="tool-%s"' % func) in html
        assert (func + "()") in html
        card = re.search(r'<article class="tool" id="tool-%s".*?</article>' % func, html, re.S)
        assert card, func
        block = card.group(0)
        assert block.count("<h4>") == 1, func  # title shown once per card
        assert "Parâmetros da função" in block and "Parâmetros gerados" in block, func
        assert "param-table" in block, func
    assert 'lang="pt-BR"' in html
    assert "Print resolution (DPI)" in html
    assert "600 DPI" in html


def test_internal_links_and_local_assets_resolve():
    _, parser = _parse()
    for href in parser.hrefs:
        if href.startswith("#"):
            assert href[1:] in parser.ids, href
    for src in parser.srcs:
        assert not src.startswith(("http://", "https://", "//")), src
        assert (MANUAL / src).exists(), src
    for href in parser.hrefs:
        if href and not href.startswith(("#", "http://", "https://", "mailto:")):
            assert (MANUAL / href).exists(), href


def test_manual_has_no_external_rendering_dependencies():
    html, _ = _parse()
    assert "fonts.googleapis" not in html
    assert "fonts.gstatic" not in html
    assert "cdn." not in html.lower()
    assert "<script src=\"http" not in html
    assert "<link rel=\"stylesheet\" href=\"http" not in html


def test_curated_links_and_glossary_are_complete():
    assert len(manual_data.GLOSSARY) >= 50
    for group, items in manual_data.REFERENCES:
        assert group and items
        for label, url in items:
            assert label.strip() and url.startswith("https://"), (label, url)
    for func, doc in reference.REF.items():
        for key in ("summary", "when", "result"):
            assert doc.get(key, "").strip(), (func, key)
        assert len(doc.get("steps", [])) >= 2, func
    glossary = [t for t, _ in manual_data.GLOSSARY]
    assert len(glossary) == len(set(glossary))
    html, _ = _parse()
    assert not re.search(r"<script(?![^>]*\bsrc=)|onclick=", html)
