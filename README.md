# LCZ4QGIS

QGIS plugin that exposes **[LCZ4py](https://github.com/ByMaxAnjos/LCZ4py)** (Local Climate Zones) as 41 Processing
algorithms: Toolbox, batch mode, Model Designer, `qgis_process` and the Python console all work out of the box.

## Documentation
- **[Manual do LCZ4QGIS (HTML)](manual/index.html)** and **[PDF](manual/LCZ4QGIS-Manual.pdf)** (Portuguese, A4):
  installation, fundamentals, eight guided QGIS tracks, reference for all 41 tools, batch/Model Designer/CLI/Python recipes,
  troubleshooting, best practices, glossary and references. Built on the LCZ visual template; self-contained HTML with local CSS/JS/assets.
- **[Function guide](docs/ALGORITHMS.md)** (English) — plain-language reference for all 41 tools, including every input
  parameter (with key, type, default and choices) and every generated output; the same text appears in the **Help** panel
  of every algorithm in the QGIS Processing Toolbox.
- **Publication figures:** every figure-producing tool exposes advanced **Figure style** (`default`, `nature`, `science`, `generic_bw`)
  and **Print resolution (DPI)** — default **300 DPI** (range 72–1200; use 600 for high-detail line art or print). The style sets
  physical size and typography; the DPI controls the saved PNG resolution. The manual's reference and in-plugin Help explain both.
- Regenerate after changing tools or help text:
  ```bash
  python3 tools/build_docs.py   # regenerate docs/ALGORITHMS.md from lcz4qgis/docs.py (also the in-plugin help source)
  python3 manual/build.py       # regenerate manual/index.html + manual/LCZ4QGIS-Manual.pdf (needs playwright)
  ```

## How it works
QGIS 3.x ships Python 3.9 while LCZ4py needs 3.10+ and a different GDAL stack, so the plugin never imports it.
Each algorithm writes a small JSON job, runs `runner.py` in a separate Python and reads progress/results back
(`QgsBlockingProcess`, cancellable; the whole process group is killed on cancel).

- `specs.py`: one declarative entry per LCZ4py function (parameters, outputs, help).
- `algorithm.py`: one generic `QgsProcessingAlgorithm` built from a spec.
- `runner.py`: runs in the external Python; adapts inputs (stations, tables, ROI, stacks) and writes outputs
  (GeoTIFF with the LCZ colour table and band names, CSV, GeoPackage, PNG).
- `figures.py`: built-in **LCZ4QGIS figures** dock — shows each PNG inside QGIS after a figure tool runs, with session history,
  fit/zoom/1:1 controls and shortcuts to open the file or folder. Can be reopened from the toolbar/menu; disable auto-open with
  *Open after run*.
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
