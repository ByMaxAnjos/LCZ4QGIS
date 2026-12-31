"""Runner check: python -m pytest tests/   (run with the Python that has LCZ4py)."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

rasterio = pytest.importorskip("rasterio")
pytest.importorskip("LCZ4py")
from rasterio.transform import from_origin  # noqa: E402

RUNNER = Path(__file__).resolve().parents[1] / "lcz4qgis" / "runner.py"


@pytest.fixture()
def lcz_tif(tmp_path):
    rng = np.random.default_rng(1)
    arr = rng.integers(1, 18, size=(40, 40)).astype("uint8")
    p = tmp_path / "lcz.tif"
    with rasterio.open(p, "w", driver="GTiff", height=40, width=40, count=1, dtype="uint8",
                       crs="EPSG:32633", transform=from_origin(390000, 5820000, 100, 100), nodata=0) as d:
        d.write(arr, 1)
    return p


def run(job, tmp_path):
    jf = tmp_path / "job.json"
    jf.write_text(json.dumps(job))
    job["workdir"] = str(tmp_path / "work")
    jf.write_text(json.dumps(job))
    p = subprocess.run([sys.executable, "-I", str(RUNNER), str(jf)], capture_output=True, text=True, timeout=300)
    lines = [json.loads(line) for line in p.stdout.splitlines()]  # stdout must be JSON only
    assert not jf.exists(), "job file (may hold secrets) must be deleted"
    return p, lines


def result_of(lines):
    errs = [m for m in lines if "error" in m]
    assert not errs, errs
    return next(m["result"] for m in lines if "result" in m)


def test_cal_area(lcz_tif, tmp_path):
    out = {"key": "TABLE", "kind": "table", "attr": "df", "path": str(tmp_path / "a.csv")}
    fg = {"key": "FIGURE", "kind": "figure", "attr": "fig", "path": str(tmp_path / "a.png")}
    _, lines = run({"func": "lcz_cal_area", "kwargs": {"plot_type": "bar"},
                    "inputs": {"x": {"adapter": "path", "path": str(lcz_tif)}}, "outputs": [out, fg]}, tmp_path)
    r = result_of(lines)
    assert Path(r["outputs"]["TABLE"]).stat().st_size > 0
    assert Path(r["outputs"]["FIGURE"]).read_bytes()[:4] == b"\x89PNG"


def test_anthropogenic_heat_raster_and_georef(lcz_tif, tmp_path):
    out = {"key": "OUTPUT", "kind": "raster", "attr": "array", "template": "lcz_classes", "path": str(tmp_path / "h.tif")}
    _, lines = run({"func": "lcz_anthropogenic_heat", "kwargs": {},
                    "inputs": {"lcz_classes": {"adapter": "array", "path": str(lcz_tif)}},
                    "georef_from": {"transform": ["lcz_classes"], "crs": ["lcz_classes"]}, "outputs": [out]}, tmp_path)
    r = result_of(lines)
    with rasterio.open(r["outputs"]["OUTPUT"]) as ds:
        assert ds.crs.to_epsg() == 32633 and ds.width == 40


def test_get_parameters_stack(lcz_tif, tmp_path):
    out = {"key": "OUTPUT", "kind": "raster", "attr": "path", "template": "x", "path": str(tmp_path / "p.tif")}
    _, lines = run({"func": "lcz_get_parameters", "kwargs": {"istack": True, "isave": True},
                    "inputs": {"x": {"adapter": "path_georef", "path": str(lcz_tif)}}, "outputs": [out]}, tmp_path)
    r = result_of(lines)
    with rasterio.open(r["outputs"]["OUTPUT"]) as ds:
        assert ds.count > 10


def test_error_is_reported_as_json(tmp_path):
    _, lines = run({"func": "lcz_cal_area", "kwargs": {}, "inputs": {"x": {"adapter": "path", "path": "/nope.tif"}},
                    "outputs": []}, tmp_path)
    assert any("error" in m for m in lines)


def _load_runner():
    """Import runner.py without letting it hijack pytest's stdout (it redirects prints to stderr on import)."""
    import importlib.util
    saved = sys.stdout
    spec = importlib.util.spec_from_file_location("lcz_runner_under_test", RUNNER)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.stdout = saved
    return mod


def test_partial_failures_are_surfaced_as_warnings():
    runner = _load_runner()
    assert runner.failure_notes({"failed_variables": []}) == []
    assert runner.failure_notes("a path string") == []
    note = runner.failure_notes({"failed_variables": [("hi_90", "vsicurl failed"), ("zdm_0", "timeout")]})[0]
    assert "2 variable(s)" in note and "hi_90" in note and "zdm_0" in note
    many = runner.failure_notes({"failed_variables": [(f"v{i}", "x") for i in range(20)]})[0]
    assert "20 variable(s)" in many and many.count(",") <= 12 and "..." in many
