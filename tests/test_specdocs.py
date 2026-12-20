"""specdocs expands every declarative input into the widgets the dialog really creates."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lcz4qgis"))
import specdocs  # noqa: E402
import specs  # noqa: E402

BY_FUNC = {s["func"]: s for s in specs.SPECS}


def test_param_rows_are_unique_and_complete():
    for spec in specs.SPECS:
        rows = specdocs.param_rows(spec)
        keys = [r["key"] for r in rows]
        assert len(keys) == len(set(keys)), (spec["func"], sorted(keys))
        for r in rows:
            assert r["label"].strip() and r["key"].strip(), spec["func"]
            assert r["type"] in specdocs.TYPE_LABELS["en"], (spec["func"], r["type"])
            assert specdocs.type_label(r, "pt") and specdocs.requirement_text(r, "pt")
            assert specdocs.detail_text(r, "en") and specdocs.detail_text(r, "pt")


def test_composite_kinds_expand_to_the_real_widgets():
    city = [r["key"] for r in specdocs.param_rows(BY_FUNC["lcz_get_map"])]
    assert city[:2] == ["CITY", "ROI"]
    stations = [r["key"] for r in specdocs.param_rows(BY_FUNC["lcz_uhi_intensity"])]
    for suffix in ("", "_DATE", "_VALUE", "_STATION", "_LAT", "_LON"):
        assert "STATIONS" + suffix in stations
    table = [r["key"] for r in specdocs.param_rows(BY_FUNC["lcz_climate_compute_spi"])]
    for suffix in ("", "_DATE", "_GROUP"):
        assert "INPUT_TABLE" + suffix in table
    utci = [r["key"] for r in specdocs.param_rows(BY_FUNC["lcz_utci"])]
    assert "AIR_TEMP" in utci and "AIR_TEMP_VALUE" in utci
    clip = [r["key"] for r in specdocs.param_rows(BY_FUNC["lcz_plot_interp"])]
    assert "PERCENTILE_CLIP_MIN" in clip and "PERCENTILE_CLIP_MAX" in clip


def test_outputs_include_the_implicit_html_report_only_when_relevant():
    plot = specdocs.output_rows(BY_FUNC["lcz_plot_map"])
    assert [r["key"] for r in plot] == ["FIGURE", "REPORT"]
    assert plot[1]["implicit"] and plot[1]["format"] == "HTML"
    table = specdocs.output_rows(BY_FUNC["lcz_cal_area"])
    assert [r["key"] for r in table] == ["TABLE", "FIGURE", "REPORT"]
    stack = specdocs.output_rows(BY_FUNC["lcz_get_lst"])
    assert [r["key"] for r in stack] == ["OUTPUT"] and stack[0]["has_bands"]
    assert specdocs.output_rows(BY_FUNC["lcz_clear_cache"]) == []
