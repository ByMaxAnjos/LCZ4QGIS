"""LCZ4QGIS runner - executes ONE LCZ4py call in the external Python.

Runs ONLY in the external interpreter (Python >= 3.10 with LCZ4py installed);
the QGIS plugin never imports this file.

Protocol
--------
argv[1]: path of a JSON job file (deleted right after reading; may hold secrets)
        (stdin is used instead when no argument is given)
        job = {func, kwargs, inputs, secrets, outputs, workdir, lang}
stdout: JSON lines    {"pid":n} {"progress":0-100} {"log":str} {"warn":str}
                      {"result":{"outputs":{KEY:path}, "stats":{...}}}
                      {"error":str, "trace":str}
stderr: everything the library prints (forwarded to the QGIS log by the plugin)
"""
import json
import os
import shutil
import sys
import traceback

# QGIS leaks its own GDAL/PROJ data dirs into children; wheels carry their own and would clash.
for _k in list(os.environ):
    if _k.startswith(("GDAL_", "PROJ_", "DYLD_", "PYTHONHOME", "PYTHONPATH")) or _k == "LD_LIBRARY_PATH":
        os.environ.pop(_k, None)

_OUT = sys.stdout
sys.stdout = sys.stderr  # library prints must never corrupt the JSON channel


def emit(**kw):
    _OUT.write(json.dumps(kw, default=str) + "\n")
    _OUT.flush()


# ----------------------------------------------------------------------------
# Input adapters: description (JSON) -> Python object handed to LCZ4py
# ----------------------------------------------------------------------------
GEOREF = {}  # kwarg name -> (transform, crs) of rasters read as arrays


def _read_vector(path):
    import pyogrio
    return pyogrio.read_dataframe(path)


_ALIASES = {  # names LCZ4py's column matcher treats as the same thing (case-insensitive)
    "latitude": {"lat", "latitude"}, "longitude": {"lon", "long", "longitude"},
    "date": {"date", "time", "timestamp", "datetime"},
}


def _rename(df, mapping):
    """Rename the chosen fields to canonical names and drop look-alike columns that would clash."""
    chosen = {src for src in mapping.values() if src}
    for dst, src in mapping.items():
        if dst in _ALIASES and (src or dst in df.columns):
            clash = [c for c in df.columns if c.lower() in _ALIASES[dst] and c != src and c not in chosen
                     and c != dst]
            df = df.drop(columns=clash)
    ren = {src: dst for dst, src in mapping.items() if src and src in df.columns and src != dst}
    return df.rename(columns=ren)


def adapt(name, spec):
    kind = spec["adapter"]
    path = spec.get("path")
    if kind == "path":
        return path
    if kind == "path_georef":  # pass the path, but remember its georeference for array outputs
        import rasterio
        with rasterio.open(path) as ds:
            GEOREF[name] = (ds.transform, ds.crs)
        return path
    if kind == "gdf":
        gdf = _read_vector(path)
        if gdf.crs is not None and gdf.crs.to_epsg() != 4326:
            gdf = gdf.to_crs(4326)
        return gdf
    if kind in ("stations", "table"):
        import pandas as pd
        df = _read_vector(path)
        f = spec.get("fields", {})
        geom = getattr(df, "geometry", None)
        if kind == "stations" and geom is not None and not geom.isna().all() \
                and not (f.get("lat") and f.get("lon")):
            g = df.to_crs(4326)
            df = pd.DataFrame(df.drop(columns=df.geometry.name))
            df = df.drop(columns=[c for c in df.columns if c.lower() in _ALIASES["latitude"] | _ALIASES["longitude"]])
            df["longitude"], df["latitude"] = g.geometry.x.values, g.geometry.y.values
        elif hasattr(df, "geometry"):
            df = pd.DataFrame(df.drop(columns=df.geometry.name, errors="ignore"))
        df = _rename(df, {"latitude": f.get("lat"), "longitude": f.get("lon"),
                          "date": f.get("date"), "code_muni": f.get("group")})
        if kind == "table":
            if "code_muni" not in df.columns:
                df["code_muni"] = "all"
            if "date" in df.columns:
                df["date"] = pd.to_datetime(df["date"])
        return df
    if kind in ("array", "array_or_const"):
        import rasterio
        with rasterio.open(path) as ds:
            arr = ds.read(masked=True).astype("float64").filled(float("nan"))
            GEOREF[name] = (ds.transform, ds.crs)
        return arr[0] if arr.shape[0] == 1 else arr
    if kind == "grid_result":
        import rasterio
        from LCZ4py import LCZGridResult
        with rasterio.open(path) as ds:
            arr = ds.read().astype("float32")
            bands = [d or f"band_{i + 1}" for i, d in enumerate(ds.descriptions)]
            GEOREF[name] = (ds.transform, ds.crs)
        variables = sorted({b.rsplit("_", 1)[0] for b in bands}) if any("_" in b for b in bands) else None
        return LCZGridResult(path=path, array=arr, bands=bands, variables=variables)
    raise ValueError(f"unknown adapter {kind!r}")


# ----------------------------------------------------------------------------
# Output writers
# ----------------------------------------------------------------------------
def _lcz_colormap(dst_path):
    import rasterio
    from LCZ4py._internal.lcz_parameters_data import LCZ_COLORS
    cmap = {0: (0, 0, 0, 0)}
    for i, c in enumerate(LCZ_COLORS, start=1):
        cmap[i] = tuple(int(c[j:j + 2], 16) for j in (1, 3, 5)) + (255,)
    with rasterio.open(dst_path, "r+") as ds:
        if ds.count == 1 and ds.dtypes[0] in ("uint8", "uint16"):
            ds.write_colormap(1, cmap)


def _set_descriptions(path, names):
    import rasterio
    with rasterio.open(path, "r+") as ds:
        for i, n in enumerate(names[: ds.count], start=1):
            ds.set_band_description(i, str(n))


def write_raster(value, dest, out, job):
    import numpy as np
    import rasterio
    if isinstance(value, (str, os.PathLike)):
        shutil.copyfile(value, dest)
    else:
        arr = np.asarray(value)
        tpl = GEOREF.get(out.get("template", ""))
        if tpl is None or arr.ndim == 0 or arr.size < 4:
            emit(warn=f"{out['key']}: result has no georeference; value={arr.tolist()}")
            return False
        arr = arr if arr.ndim == 3 else arr[None]
        arr = np.where(np.isnan(arr.astype("float64")), -9999, arr).astype("float32") \
            if arr.dtype.kind == "f" else arr
        with rasterio.open(dest, "w", driver="GTiff", height=arr.shape[1], width=arr.shape[2],
                           count=arr.shape[0], dtype=arr.dtype, crs=tpl[1], transform=tpl[0],
                           nodata=-9999 if arr.dtype.kind == "f" else None, compress="deflate") as d:
            d.write(arr)
    if out.get("colormap"):
        try:
            _lcz_colormap(dest)
        except Exception as e:  # cosmetic only
            emit(warn=f"colormap not applied: {e}")
    return True


def write_table(value, dest):
    if hasattr(value, "write_csv"):          # polars
        value.write_csv(dest)
    elif hasattr(value, "to_csv"):           # pandas
        value.to_csv(dest, index=False)
    elif isinstance(value, dict):
        import csv
        with open(dest, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["key", "value"])
            w.writerows(value.items())
    else:
        raise TypeError(f"cannot write table from {type(value).__name__}")


def write_vector(value, dest):
    value.to_file(dest, driver="GPKG")


def figure_dpi(value):
    """Validated static-figure export resolution (publication floor: 300 DPI by default)."""
    if value in (None, ""):
        return 300
    try:
        dpi = int(value)
    except (TypeError, ValueError):
        raise ValueError("Print resolution (DPI) must be an integer between 72 and 1200.")
    if not 72 <= dpi <= 1200:
        raise ValueError("Print resolution (DPI) must be between 72 and 1200.")
    return dpi


def write_figure(value, dest, dpi=None):
    dpi = figure_dpi(dpi)
    if isinstance(value, (list, tuple)):  # e.g. one figure per parameter
        root, ext = os.path.splitext(dest)
        first = None
        for i, fig in enumerate(value):
            p = write_figure(fig, dest if i == 0 else f"{root}_{i + 1}{ext}", dpi=dpi)
            first = first or p
        return first
    if hasattr(value, "savefig"):
        value.savefig(dest, dpi=dpi, bbox_inches="tight")
        return dest
    if hasattr(value, "write_image"):        # plotly
        try:
            value.write_image(dest)
            return dest
        except Exception:
            alt = os.path.splitext(dest)[0] + ".html"
            value.write_html(alt)
            emit(warn=f"static export unavailable, interactive figure saved to {alt}")
            return alt
    raise TypeError(f"cannot write figure from {type(value).__name__}")


def failure_notes(result):
    """Warnings for partial failures LCZ4py only logs (e.g. lcz_get_ucp: one variable could not be downloaded)."""
    failed = result.get("failed_variables") if isinstance(result, dict) else None
    if not failed:
        return []
    names = [str(f[0]) if isinstance(f, (list, tuple)) and f else str(f) for f in failed]
    shown = ", ".join(names[:12]) + (" ..." if len(names) > 12 else "")
    return [f"{len(names)} variable(s) could not be processed and are missing from the result: {shown}. "
            "This is usually a network problem; run again (finished downloads are cached)."]


def pick(result, attr):
    if attr in (".", "", None):
        return result
    obj = result
    for part in attr.split("."):
        obj = obj.get(part) if isinstance(obj, dict) else getattr(obj, part, None)
        if obj is None:
            return None
    return obj


# ----------------------------------------------------------------------------
def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as fh:
            job = json.load(fh)
        try:
            os.remove(sys.argv[1])  # secrets must not linger on disk
        except OSError:
            pass
    else:
        job = json.load(sys.stdin)
    if hasattr(os, "setsid"):
        try:
            os.setsid()  # own process group so the plugin can kill dask/mp children
        except OSError:
            pass
    emit(pid=os.getpid())
    os.makedirs(job["workdir"], exist_ok=True)
    os.chdir(job["workdir"])
    os.environ.setdefault("MPLBACKEND", "Agg")

    emit(progress=2, log="Importing LCZ4py ...")
    import LCZ4py  # noqa: F401  (fail early with a clear message)
    fn = getattr(LCZ4py, job["func"])

    kwargs = dict(job.get("kwargs", {}))
    for name, spec in job.get("inputs", {}).items():
        kwargs[name] = adapt(name, spec)
    for const_name, value in job.get("secrets", {}).items():
        if value:
            kwargs[const_name] = value
    # post-adapter injections (georef for array functions)
    for target, candidates in job.get("georef_from", {}).items():
        for src in candidates:
            if src in GEOREF:
                kwargs[target] = GEOREF[src][0] if target == "transform" else GEOREF[src][1]
                break
    for k, v in list(kwargs.items()):
        if isinstance(v, str) and v.startswith("~"):
            kwargs[k] = os.path.expanduser(v)
        elif k in ("bbox", "percentile_clip") and isinstance(v, list):
            kwargs[k] = tuple(v)
        elif k in ("ref_start", "ref_end") and v:
            import pandas as pd
            kwargs[k] = pd.Timestamp(v)
    if "lang" in job and "lang" in fn.__code__.co_varnames[: fn.__code__.co_argcount + fn.__code__.co_kwonlyargcount]:
        kwargs["lang"] = job["lang"]

    emit(progress=10, log=f"Running {job['func']} ...")
    result = fn(**kwargs)
    emit(progress=80)

    produced, cache = {}, {None: result}
    for out in job.get("outputs", []):
        dest = out["path"]
        key = out["key"]
        try:
            res = result
            if out.get("override"):
                ck = json.dumps(out["override"])
                if ck not in cache:
                    emit(log=f"Re-running with {out['override']} for {key} ...")
                    cache[ck] = fn(**{**kwargs, **out["override"]})
                res = cache[ck]
            value = pick(res, out.get("attr", "."))
            if value is None and out.get("fallback_self"):
                value = res  # e.g. lcz_get_parameters(iselect=...) returns a bare ndarray
            if value is None:
                emit(warn=f"{key}: nothing to write (attribute {out.get('attr')!r} is empty)")
                continue
            kind = out["kind"]
            ok = True
            if kind == "raster":
                ok = write_raster(value, dest, out, job)
                if ok and out.get("bands_attr"):
                    names = pick(res, out["bands_attr"])
                    if names:
                        _set_descriptions(dest, list(names))
                elif ok and out.get("bands_kwarg") and kwargs.get(out["bands_kwarg"]):
                    _set_descriptions(dest, list(kwargs[out["bands_kwarg"]]))
            elif kind == "table":
                write_table(value, dest)
            elif kind == "vector":
                write_vector(value, dest)
            elif kind == "figure":
                dest = write_figure(value, dest, kwargs.get("dpi"))
            if ok:
                produced[key] = dest
        except Exception as e:  # one bad optional output must not lose the others
            emit(warn=f"{key}: {type(e).__name__}: {e}")

    for note in failure_notes(result):
        emit(warn=note)
    stats = pick(result, "stats")
    if isinstance(result, (int, float, str)):
        stats = {"result": result}
    emit(progress=100, result={"outputs": produced,
                               "stats": stats if isinstance(stats, dict) else {}})


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except BaseException as exc:  # noqa: BLE001
        emit(error=f"{type(exc).__name__}: {exc}", trace=traceback.format_exc())
        sys.exit(1)
