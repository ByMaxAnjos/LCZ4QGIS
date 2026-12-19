# LCZ4QGIS

QGIS plugin that exposes **[LCZ4py](https://github.com/ByMaxAnjos/LCZ4py)** (Local Climate Zones) as 41 Processing
algorithms: Toolbox, batch mode, Model Designer, `qgis_process` and the Python console all work out of the box.

## Documentation
- **[Function guide](docs/ALGORITHMS.md)** — plain-language guide to all 41 tools: when to use each one, a step-by-step QGIS example,
  what the output means, key terms explained, related tools, and links to LCZ4py source code, English and Portuguese tutorial
  notebooks, and reference datasets.
- The same guide appears in the **Help** panel of every algorithm in the QGIS Processing Toolbox.
- The Markdown guide is generated from `lcz4qgis/docs.py` (the single source of truth for in-plugin help) with
  `python3 tools/build_docs.py`.

## How it works
QGIS 3.x ships Python 3.9 while LCZ4py needs 3.10+ and a different GDAL stack, so the plugin never imports it.
Each algorithm writes a small JSON job, runs `runner.py` in a separate Python and reads progress/results back
(`QgsBlockingProcess`, cancellable; the whole process group is killed on cancel).

- `specs.py`: one declarative entry per LCZ4py function (parameters, outputs, help).
- `algorithm.py`: one generic `QgsProcessingAlgorithm` built from a spec.
- `runner.py`: runs in the external Python; adapts inputs (stations, tables, ROI, stacks) and writes outputs
  (GeoTIFF with the LCZ colour table and band names, CSV, GeoPackage, PNG).
- `env.py` / `options.py`: environment discovery, `uv`-managed venv installer, *Settings > Options > LCZ4QGIS*.
- `brand.py`: the LCZ palette and shared styling for the icon, settings page, algorithm help and HTML reports.
- `docs.py`: didactic content (summary, examples, glossary, links) for every tool; shared by the Processing help and the Markdown guide.

## Install (development)
```bash
ln -s "$PWD/lcz4qgis" "$HOME/Library/Application Support/QGIS/QGIS3/profiles/default/python/plugins/lcz4qgis"
```
Enable it in *Plugins > Manage*, then open *Settings > Options > LCZ4QGIS* and either
**Install / update LCZ4py** (needs [`uv`](https://docs.astral.sh/uv/); creates a Python 3.12 venv) or pick an existing
Python (conda, venv ...) that has LCZ4py. The default *Package source* is `LCZ4py>=0.2` (PyPI); it can also be a git URL or a local folder.

Stations: choose a point layer or table plus the date, value and station-id fields; latitude/longitude come from the
geometry, or from two numeric fields.

## Tests
```bash
/path/to/python-with-LCZ4py -m pytest tests/      # runner + specs checked against the installed LCZ4py signatures
```
Needs no QGIS. End-to-end through QGIS: `qgis_process plugins enable lcz4qgis`, `qgis_process list`.

## Not included
Library helpers that are not user tools (`krige_predict`, `rbf_predict`, `idw_predict`, `raster_to_geoarrow`,
`parameter_names`, `read_with_warped_vrt`, `lcz_list_pc_assets`, result classes). Figures are static PNG (the Plotly
renderer is not exposed). UI strings are English; LCZ4py's own messages follow the QGIS locale (en/pt/es/zh).
