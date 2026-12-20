"""Publication figure controls: DPI/style parameters and the runner export path."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lcz4qgis"))
import specs  # noqa: E402

FIG_SPECS = [s for s in specs.SPECS if any(o["kind"] == "figure" for o in s["outputs"])]


def test_every_figure_tool_has_publication_quality_options():
    assert len(FIG_SPECS) >= 15
    for spec in FIG_SPECS:
        params = {p["key"]: p for p in spec["params"]}
        assert "DPI" in params, spec["func"]
        dpi = params["DPI"]
        assert dpi["kind"] == "int" and dpi["kw"] == "dpi"
        assert dpi["default"] == 300 and dpi["adv"] is True
        assert (dpi["min"], dpi["max"]) == (72, 1200)
        assert "STYLE" in params, spec["func"]
        style = params["STYLE"]
        assert style["adv"] is True and style["default"] == "default"
        assert style["options"] == specs.STYLES


def test_runner_export_honours_dpi(tmp_path):
    runner = ROOT / "lcz4qgis" / "runner.py"
    out = tmp_path / "result.json"
    code = """
import importlib.util, json, pathlib, sys
spec = importlib.util.spec_from_file_location("lcz_runner", sys.argv[1])
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
calls = []
class FakeFig:
    def savefig(self, dest, **kw):
        calls.append([pathlib.Path(dest).name, kw])
d = pathlib.Path(sys.argv[2])
f = FakeFig()
mod.write_figure(f, str(d / "a.png"), 600)
mod.write_figure([f, f], str(d / "b.png"), 300)
mod.write_figure(f, str(d / "c.png"))
for bad in (0, 71, 1201, "x"):
    try:
        mod.write_figure(f, str(d / "x.png"), bad)
    except ValueError:
        pass
    else:
        raise AssertionError(bad)
pathlib.Path(sys.argv[3]).write_text(json.dumps(calls))
"""
    proc = subprocess.run([sys.executable, "-I", "-c", code, str(runner), str(tmp_path), str(out)],
                          capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0, proc.stderr
    calls = json.loads(out.read_text())
    assert calls[0] == ["a.png", {"dpi": 600, "bbox_inches": "tight"}]
    assert [c[0] for c in calls[1:3]] == ["b.png", "b_2.png"]
    assert all(c[1]["dpi"] == 300 for c in calls[1:])
    assert calls[3] == ["c.png", {"dpi": 300, "bbox_inches": "tight"}]
    assert len(calls) == 4  # invalid resolutions never reached savefig
