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
