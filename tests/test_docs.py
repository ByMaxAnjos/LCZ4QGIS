"""The didactic guide must stay complete, linked and in sync with docs/ALGORITHMS.md."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lcz4qgis"))
sys.path.insert(0, str(ROOT))
import docs  # noqa: E402
import specs  # noqa: E402
from lcz4qgis import brand  # noqa: E402

SPECS = specs.SPECS
FUNCS = [s["func"] for s in SPECS]


def test_every_tool_is_documented():
    assert set(docs.DOCS) == set(FUNCS)
    assert set(docs.SOURCES) == set(FUNCS)
    assert set(docs.TUTORIALS) == set(FUNCS)


def test_each_doc_has_required_parts():
    for func in FUNCS:
        doc = docs.DOCS[func]
        for key in ("summary", "when", "example_title", "result"):
            assert isinstance(doc.get(key), str) and doc[key].strip(), (func, key)
        assert isinstance(doc.get("example"), list) and len(doc["example"]) >= 2, func
        assert all(isinstance(step, str) and step.strip() for step in doc["example"]), func
        assert doc.get("terms") and doc.get("related") and doc.get("links"), func


def test_terms_related_and_links_are_valid():
    for func in FUNCS:
        doc = docs.DOCS[func]
        for term in doc["terms"]:
            assert term in docs.GLOSSARY, (func, term)
        assert len(doc["terms"]) == len(set(doc["terms"])), func
        for other in doc["related"]:
            assert other in FUNCS and other != func, (func, other)
        assert len(doc["related"]) == len(set(doc["related"])), func
        links = docs.links_for(func)
        assert len(links) >= 4, func  # source + EN and PT tutorials + at least one reference
        urls = [url for _, url in links]
        assert len(urls) == len(set(urls)), func
        assert all(label.strip() and url.startswith("https://") for label, url in links), func


def test_glossary_is_clean():
    for key, definition in docs.GLOSSARY.items():
        assert key.strip() == key and definition.strip()
        assert len(definition) >= 30, key


def test_figure_quality_guidance_is_generated():
    generated = docs.render_markdown(SPECS)
    fig_count = sum(1 for s in SPECS if any(o["kind"] == "figure" for o in s["outputs"]))
    assert fig_count >= 15
    assert generated.count("**Figure quality.**") == fig_count
    assert "Print resolution (DPI)" in generated
    assert "600" in generated


def test_every_tool_lists_input_parameters_and_generated_outputs():
    generated = docs.render_markdown(SPECS)
    assert generated.count("**Input parameters.**") == len(FUNCS)
    assert generated.count("**Generated outputs.**") == len(FUNCS)
    assert generated.count("| Parameter | Key | Type | Required | Advanced | Default / choices |") == len(FUNCS)
    # composite widgets and advanced publication controls are expanded
    assert "| Print resolution (DPI) | `DPI` | Integer | Yes | yes | default: 300; min 72; max 1200 |" in generated
    assert "City (name, resolved by OpenStreetMap) | `CITY`" in generated
    assert "| ...or area of interest (polygons) | `ROI` |" in generated
    assert "`STATIONS_DATE`" in generated or "STATIONS_DATE" in generated
    assert "| Report (HTML) | `REPORT` | HTML | optional; optional HTML report" in generated
    # scatter/radar inputs added to Plot LCZ morphological parameters are documented
    assert "LCZ_REF" in generated and "INDEX_X" in generated


def test_help_html_lists_parameters_without_repeating_the_tool_title():
    spec = next(s for s in SPECS if s["func"] == "lcz_get_map")
    text = brand.help_html(
        spec["title"], spec["group"], docs.DOCS[spec["func"]]["summary"], spec["func"],
        doc=docs.DOCS[spec["func"]], terms=docs.terms_for(spec["func"]),
        links=docs.links_for(spec["func"]), spec=spec)
    assert "<h2" not in text  # QGIS already shows the algorithm title above the help text
    assert "PARAMETERS" in text and "GENERATED OUTPUTS" in text
    assert "CACHE_DIR" in text and "LCZ colour table included" in text
    assert "Get LCZ map (global)" not in text


def test_committed_markdown_guide_is_current():
    path = ROOT / "docs" / "ALGORITHMS.md"
    assert path.exists()
    generated = docs.render_markdown(SPECS)
    assert path.read_text(encoding="utf-8") == generated, "run python3 tools/build_docs.py"
    for func in FUNCS:
        assert '<a id="%s"></a>' % func in generated
