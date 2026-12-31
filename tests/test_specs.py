"""specs.py must match the installed LCZ4py signatures and have unique Processing keys."""
import inspect
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lcz4qgis"))
import specs  # noqa: E402

LCZ4py = pytest.importorskip("LCZ4py")
SPECS = specs.SPECS
EXTRA_KW = {"auth": (), "stations": ("data_frame", "var", "station_id"), "city_or_roi": ("city", "roi")}
SECRETS = lambda p: [k for k, _ in p.get("secrets", ())]  # noqa: E731


def kwargs_of(spec):
    names = list(spec.get("fixed", {}))
    for p in spec["params"]:
        names += EXTRA_KW.get(p["kind"], (p["kw"],)) + tuple(SECRETS(p))
    for o in spec["outputs"]:
        names += list(o.get("override", {}))
    return names


@pytest.mark.parametrize("spec", SPECS, ids=lambda s: s["func"])
def test_kwargs_exist_in_signature(spec):
    fn = getattr(LCZ4py, spec["func"])
    params = inspect.signature(fn).parameters
    bad = [k for k in kwargs_of(spec) if k not in params]
    assert not bad, f"{spec['func']}: unknown kwargs {bad}"
    required = {n for n, p in params.items() if p.default is p.empty and p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)}
    missing = required - set(kwargs_of(spec))
    assert not missing, f"{spec['func']}: required args never provided {missing}"


@pytest.mark.parametrize("spec", SPECS, ids=lambda s: s["func"])
def test_processing_keys_unique(spec):
    keys = ["REPORT"]
    for p in spec["params"]:
        k, key = p["kind"], p["key"]
        keys.append(key)
        keys += {"table": [key + "_DATE", key + "_GROUP"],
                 "stations": [key + s for s in ("_DATE", "_VALUE", "_STATION", "_LAT", "_LON")],
                 "city_or_roi": ["ROI"], "raster_or_number": [key + "_VALUE"]}.get(k, [])
    keys += [o["key"] for o in spec["outputs"]]
    assert len(keys) == len(set(keys)), [k for k in keys if keys.count(k) > 1]


def test_function_names_unique_and_exported():
    names = [s["func"] for s in SPECS]
    assert len(names) == len(set(names))
    assert all(hasattr(LCZ4py, n) for n in names)


# Arguments that are intentionally not parameters (see the comment above ADVANCED in specs.py).
DELIBERATELY_SKIPPED = {
    "lang", "verbose", "isave", "isave_map", "isave_euro", "isave_usa", "save_extension", "output_dir", "save_filename",
    "iplot", "renderer", "use_webgl", "use_datashader", "use_geoarrow", "use_duckdb", "use_pyogrio",
    "opacity", "colorscale", "basemap_source", "figsize", "rasters", "params", "transform", "crs",
    "executor", "use_processes", "use_threads", "fail_fast", "ishp", "istack",
}


@pytest.mark.parametrize("spec", SPECS, ids=lambda s: s["func"])
def test_every_lcz4py_argument_is_exposed_or_deliberately_skipped(spec):
    params = inspect.signature(getattr(LCZ4py, spec["func"])).parameters
    forgotten = sorted(set(params) - set(kwargs_of(spec)) - DELIBERATELY_SKIPPED)
    assert not forgotten, f"{spec['func']}: LCZ4py arguments neither exposed nor listed as skipped: {forgotten}"


def test_spectral_index_choices_match_lcz4py():
    """Every index LCZ4py can compute is offered, in the same names (and nothing LCZ4py does not know)."""
    offered = next(p for s in SPECS if s["func"] == "lcz_get_indices" for p in s["params"] if p["key"] == "INDICES")["options"]
    assert len(offered) == len(set(offered))
    assert set(offered) == set(LCZ4py.INDEX_FORMULAS), (set(offered) ^ set(LCZ4py.INDEX_FORMULAS))


# --- option lists must come from LCZ4py's own validation constants -----------------------------------------------------
def _opts(func, key):
    spec = next(s for s in SPECS if s["func"] == func)
    return next(p for p in spec["params"] if p["key"] == key)["options"]


def _mod(name):
    import importlib
    return importlib.import_module(name)


def test_grid_downloaders_offer_exactly_what_lcz4py_validates():
    for func, modname in (("lcz_grid_chirps", "LCZ4py.general.lcz_grid_chirps"),
                          ("lcz_grid_pollution_ghap", "LCZ4py.general.lcz_grid_pollution_ghap"),
                          ("lcz_grid_pollution_merra2", "LCZ4py.general.lcz_grid_pollution_merra2")):
        m = _mod(modname)
        assert set(_opts(func, "RESOLUTION")) == set(m._VALID_RESOLUTIONS), func
        assert set(_opts(func, "RESAMPLING")) == set(m._VALID_RESAMPLING), func
    assert set(_opts("lcz_grid_pollution_ghap", "POLLUTANTS")) == set(_mod("LCZ4py.general.lcz_grid_pollution_ghap")._VALID_POLLUTANTS)
    assert set(_opts("lcz_grid_pollution_merra2", "POLLUTANTS")) == set(_mod("LCZ4py.general.lcz_grid_pollution_merra2")._VALID_POLLUTANTS)


def test_era5_variables_match_lcz4py():
    assert set(_opts("lcz_grid_era5", "VARS")) == set(_mod("LCZ4py.general.lcz_grid_era5")._VAR_MAP)
    assert set(_opts("lcz_grid_era5_global", "VARS")) == set(_mod("LCZ4py.general.lcz_grid_era5_global")._VAR_MAP)


def test_planetary_computer_collections_and_generator_bands():
    assert set(_opts("lcz_get_planetary_computer", "COLLECTION")) == set(LCZ4py.PC_COLLECTIONS)
    assert set(_opts("lcz_get_map_generator", "BAND")) == set(_mod("LCZ4py.general.lcz_get_map_generator")._VALID_BANDS)


def test_time_frequency_options_are_accepted_by_lcz4py():
    from LCZ4py._internal import lcz_ts_utils
    assert set(_opts("lcz_ts", "TIME_FREQ")) == set(lcz_ts_utils._TIME_FREQ)
    assert set(_opts("lcz_uhi_intensity", "TIME_FREQ")) == set(_mod("LCZ4py.local.lcz_uhi_intensity")._TIME_FREQ)
    for func in ("lcz_interp_map", "lcz_anomaly_map", "lcz_interp_map_plus", "lcz_interp_eval", "lcz_interp_eval_plus"):
        assert _opts(func, "TP_RES") == ["hour", "day"], func   # anything else silently becomes hourly


def test_palettes_and_styles_match_lcz4py():
    from LCZ4py._internal import lcz_theme
    assert set(_opts("lcz_ts", "PALETTE")) == set(lcz_theme.METBREWER_PALETTES)
    assert set(_opts("lcz_plot_interp", "PALETTE")) == set(_mod("LCZ4py.local.lcz_plot_interp")._PALETTES)
    assert set(_opts("lcz_cal_area", "STYLE")) == {"default", "nature", "science", "generic_bw"}


@pytest.mark.parametrize("spec", SPECS, ids=lambda s: s["func"])
def test_a_default_run_writes_something(spec):
    """Running with the dialog defaults must not silently produce nothing (an all-optional output set did)."""
    outs = spec["outputs"]
    assert not outs or any((not o.get("optional")) or o.get("by_default") for o in outs), spec["func"]
