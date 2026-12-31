"""Declarative description of every LCZ4py tool exposed in QGIS.

One entry == one Processing algorithm. ``algorithm.py`` turns an entry into
QgsProcessingParameter* objects and a JSON job; ``runner.py`` executes it in the
external Python. Plain data only: no QGIS or LCZ4py imports here.

Parameter ``kind``s (see algorithm.py):
  raster, vector, string, number, int, bool, enum, multienum, intlist, strlist,
  field, auth, raster_or_number, city_or_roi, stations, table
"""
from __future__ import annotations

# ---------------------------------------------------------------- helpers ----


def P(kind, key, label, kw=None, **extra):
    d = {"kind": kind, "key": key, "label": label, "kw": kw or key.lower()}
    d.update(extra)
    return d


def O(key, label, kind, attr=".", **extra):
    d = {"key": key, "label": label, "kind": kind, "attr": attr}
    d.update(extra)
    return d


STYLES = ["default", "nature", "science", "generic_bw"]
TIME_FREQ = ["hour", "day", "week", "month", "year"]
BY = ["", "year", "season", "seasonyear", "month", "monthyear", "weekday", "weekend", "site", "dst", "daylight"]
VG = ["Sph", "Exp", "Gau", "Ste"]
RESAMPLING = ["average", "bilinear", "nearest"]
TP_RES = ["hour", "day"]                      # interpolation tools: LCZ4py falls back to hourly for anything else
UHI_FREQ = ["hour", "day", "month", "year"]   # lcz_uhi_intensity has no weekly option
METBREWER = ["VanGogh2", "VanGogh1", "VanGogh3", "Archambault", "Greek", "Hokusai2", "Hokusai3", "Pissarro", "Tam", "Renoir",
             "Manet", "Demuth", "Troy", "Ingres", "Cassatt1", "Cassatt2"]   # LCZ4py's MetBrewer palettes
INTERP_PALETTES = ["muted", "high", "viridi", "deep"]  # diverging, viridis, cividis, Blues
SPECTRAL_INDICES = [  # LCZ4py.INDEX_FORMULAS, grouped as in the LCZ4py documentation (tests keep this list in sync)
    "NDVI", "EVI", "SAVI", "MSAVI", "GNDVI", "GRNDVI", "ARVI", "VARI", "CIG", "CVI", "TVI", "OSAVI", "RDVI", "DVI",
    "IPVI", "WDVI", "TNDVI", "UVI",                                                      # vegetation
    "NDWI", "MNDWI", "NDMI", "MSI", "LSWI", "AWEI_NSH", "AWEI_SH", "WI", "NDPI", "MNDWI2", "SWI", "NDTI",  # water
    "NDBI", "IBI", "EBBI", "UI", "BAEI", "NBAI", "BUI", "VIBI", "BRBA", "NBLI", "UTFVI", "ISA",          # urban
    "BSI", "SI", "BI", "CI", "RI", "SBI", "CARI", "GSI", "SOIL_MOISTURE", "IRON_OXIDE", "FERROUS_IRON",
    "SOIL_COMPOSITION",                                                                  # soil
    "LST_K", "LST_C"]                                                                    # thermal (Landsat only)
PARAM_NAMES = [  # LCZ4py.parameter_names() minus the class band
    "svf_min", "svf_max", "svf_mean", "AR_min", "AR_max", "BSF_min", "BSF_max", "BSF_mean", "ISF_min", "ISF_max",
    "ISF_mean", "PSF_min", "PSF_max", "PSF_mean", "TSF_min", "TSF_max", "TSF_mean", "HRE_min", "HRE_max", "HRE_mean",
    "TRC_min", "TRC_max", "TRC_mean", "SAD_min", "SAD_max", "SAD_mean", "SAL_min", "SAL_max", "SAL_mean", "AH_min",
    "AH_max", "AH_mean", "z0", "aspect_mean"]

TIMEF = [  # optional time filters shared by the station-based tools
    P("intlist", "YEAR", "Filter: years (e.g. 2020,2021)", adv=True, optional=True),
    P("intlist", "MONTH", "Filter: months (e.g. 6,7,8)", adv=True, optional=True),
    P("string", "START", "Filter: start (YYYY-MM-DD)", adv=True, optional=True),
    P("string", "END", "Filter: end (YYYY-MM-DD)", adv=True, optional=True),
]
FIGDPI = [  # publication output resolution; forwarded as dpi= to LCZ4py and used by runner.write_figure
    P("int", "DPI", "Print resolution (DPI)", kw="dpi", default=300, adv=True, min=72, max=1200),
]
FIGTXT = [
    P("string", "TITLE", "Title", optional=True, adv=True),
    P("string", "CAPTION", "Caption", optional=True, adv=True),
    P("enum", "STYLE", "Figure style", options=STYLES, default="default", adv=True),
] + FIGDPI
LCZ_IN = P("raster", "LCZ_MAP", "LCZ map (GeoTIFF, classes 1–17; 0 = no data)", kw="x")


def stations(var_label="Variable (field)", station=True):
    return P("stations", "STATIONS", "Station observations (points or table)", var_label=var_label, station=station)


def fig(label="Figure (PNG)", attr=".", **kw):
    return O("FIGURE", label, "figure", attr, **kw)


def tab(label="Table (CSV)", attr=".", **kw):
    return O("TABLE", label, "table", attr, **kw)


G1, G2, G3 = "1 - LCZ maps", "2 - Visualisation and area", "3 - Morphological parameters"
G4, G5 = "4 - Remote sensing", "5 - Gridded climate and environment"
G6, G7, G8 = "6 - Time series and anomalies", "7 - Urban heat island", "8 - Interpolation and geostatistics"
G9 = "9 - Climate metrics, comfort and drought indices"

# ------------------------------------------------------------------ specs ----

SPECS = [
    # ------------------------------------------------------------- 1 maps ----
    dict(func="lcz_get_map", group=G1, title="Get LCZ map (global)",
         help="Download the global LCZ map clipped to a city name or polygon study area. "
              "Only the pixels you need are downloaded (cloud-optimized GeoTIFF, COG).",
         params=[P("city_or_roi", "CITY", "City")],
         outputs=[O("OUTPUT", "LCZ map", "raster", ".", colormap=True)]),
    dict(func="lcz_get_map_euro", group=G1, title="Get LCZ map (Europe, 100 m)",
         help="Download the European 100 m LCZ map clipped to a city or polygon study area.",
         params=[P("city_or_roi", "CITY", "City")],
         outputs=[O("OUTPUT", "LCZ map", "raster", ".", colormap=True)]),
    dict(func="lcz_get_map_usa", group=G1, title="Get LCZ map (contiguous USA, CONUS)",
         help="Download the LCZ map for the contiguous United States (CONUS) clipped to a city or polygon. Use the global map outside CONUS.",
         params=[P("city_or_roi", "CITY", "City")],
         outputs=[O("OUTPUT", "LCZ map", "raster", ".", colormap=True)]),
    dict(func="lcz_get_map_generator", group=G1, title="Get LCZ map (LCZ Generator)",
         help="Download an LCZ map created with the WUDAPT LCZ Generator from its factsheet ID.",
         params=[P("string", "ID", "LCZ Generator id (empty = the example map built into LCZ4py)", optional=True),
                 P("enum", "BAND", "Band (lczFilter = filtered, lcz = raw)", options=["lczFilter", "lcz"], default="lczFilter", adv=True)],
         fixed={"isave_map": True, "save_extension": "tif"},
         outputs=[O("OUTPUT", "LCZ map", "raster", ".", colormap=True)]),
    dict(func="lcz_clear_cache", group=G1, title="Clear LCZ4py cache",
         help="Delete cached study-area boundaries and clipped maps (study_area_*, clipped_*) from ~/.lcz4r_cache. Other caches remain.",
         params=[], outputs=[]),

    # ------------------------------------------------- 2 visualise / area ----
    dict(func="lcz_plot_map", group=G2, title="Plot LCZ map",
         help="Publication-quality map of an LCZ map or a continuous stack (e.g. LST), with legend, scale bar and north arrow.",
         params=[LCZ_IN,
                 P("bool", "INCLUSIVE", "Use colour-blind palette", default=False),
                 P("enum", "DATA_TYPE", "Data type", options=["auto", "lcz", "continuous"], default="auto", adv=True),
                 P("bool", "ADD_SCALEBAR", "Scale bar", default=True, adv=True),
                 P("bool", "ADD_NORTH_ARROW", "North arrow", default=True, adv=True),
                 P("string", "SUBTITLE", "Subtitle", optional=True, adv=True)] + FIGTXT,
         outputs=[fig(attr="fig")]),
    dict(func="lcz_cal_area", group=G2, title="Calculate area per LCZ class",
         help="Area (km²) and share of each LCZ class, as a table and a bar, pie or donut chart.",
         params=[LCZ_IN,
                 P("enum", "PLOT_TYPE", "Chart type", options=["bar", "pie", "donut", "sunburst", "treemap"], default="bar"),
                 P("bool", "INCLUSIVE", "Use colour-blind palette", default=False)] + FIGTXT,
         outputs=[tab(attr="df"), fig(attr="fig")]),
    dict(func="lcz_plot_parameters", group=G2, title="Plot LCZ morphological parameters",
         help="Map a parameter stack from 'Get LCZ parameters', or chart a spectral-index stack. "
              "Scatter, radar and correlation charts also need the LCZ map (Advanced is not required); scatter needs two index names.",
         params=[P("raster", "STACK", "Parameters stack", kw="x"),
                 P("multienum", "ISELECT", "Parameters (none selected = all)", options=PARAM_NAMES, optional=True),
                 P("bool", "ALL_PARAMS", "Plot all parameters", default=False),
                 P("enum", "CHART_TYPE", "Chart type", options=["map", "scatter", "radar", "correlation"], default="map"),
                 P("raster", "LCZ_REF", "LCZ map (needed for scatter, radar and correlation)", kw="lcz_map", optional=True),
                 P("string", "INDEX_X", "Scatter: X parameter/index name (e.g. svf_mean)", optional=True),
                 P("string", "INDEX_Y", "Scatter: Y parameter/index name (e.g. BSF_mean)", optional=True),
                 P("bool", "FACET", "Facet panels into one figure", default=True),
                 P("bool", "INCLUSIVE", "Use colour-blind palette", default=False, adv=True)] + FIGTXT,
         outputs=[fig()]),
    dict(func="plot_lcz_relationship", group=G2, title="Plot LCZ vs. continuous variable",
         help="Compare a continuous raster (e.g. LST, rainfall or canopy height) across LCZ classes.",
         params=[P("raster", "LCZ_MAP", "LCZ map", kw="lcz_path"),
                 P("raster", "VARIABLE", "Variable raster", kw="variable_path"),
                 P("string", "VARIABLE_NAME", "Variable name", default="value"),
                 P("enum", "PLOT_TYPE", "Chart type", options=["box", "violin", "scatter", "heatmap"], default="box"),
                 P("enum", "AGG_FUN", "Aggregation", options=["mean", "median", "sum", "min", "max"], default="mean", adv=True),
                 P("string", "VARIABLE_UNITS", "Units", optional=True, adv=True),
                 P("bool", "INCLUSIVE", "Use colour-blind palette", default=False, adv=True),
                 P("enum", "STYLE", "Figure style", options=STYLES, default="default", adv=True)] + FIGDPI,
         outputs=[fig()]),
    dict(func="plot_grid_only", group=G2, title="Plot polygon grid",
         help="Map a polygon or point grid layer coloured by a numeric or categorical field, with an optional web basemap.",
         params=[P("vector", "GRID", "Grid (polygons)", kw="grid", adapter="gdf"),
                 P("field", "COLOR_BY", "Colour by field", parent="GRID", optional=True),
                 P("string", "CMAP", "Colormap (any matplotlib name, e.g. viridis, magma, RdYlBu_r)", default="viridis"),
                 P("bool", "ADD_BASEMAP", "Add web basemap (needs internet)", default=False),
                 P("string", "UNITS", "Units", optional=True, adv=True),
                 P("string", "TITLE", "Title", optional=True, adv=True),
                 P("enum", "STYLE", "Figure style", options=STYLES, default="default", adv=True)] + FIGDPI,
         outputs=[fig()]),

    # ------------------------------------------------------ 3 parameters ----
    dict(func="lcz_get_parameters", group=G3, title="Get LCZ parameters (34 morphological and thermal)",
         help="Assign the 34 LCZ parameters (sky view factor, roughness length, building height and more) to every "
              "pixel from the LCZ lookup table. Output: multi-band GeoTIFF, optional per-class polygons.",
         params=[dict(LCZ_IN, adapter="path_georef"),
                 P("multienum", "ISELECT", "Parameters to keep (none selected = all)", options=PARAM_NAMES, optional=True)],
         fixed={"istack": True, "isave": True},
         outputs=[O("OUTPUT", "Parameters stack", "raster", "path", template="x", fallback_self=True,
                    bands_kwarg="iselect"),
                  O("POLYGONS", "Parameters (polygons)", "vector", "gdf", override={"ishp": True, "istack": False}, optional=True)]),
    dict(func="lcz_get_ucp", group=G3, title="Get Urban Canopy Parameters (GHSL, WUMPOD, vegetation)",
         help="Download and align Urban Canopy Parameters (UCP: building height and fraction, vegetation, roughness) "
              "to the LCZ extent. Without stations the result is a raster stack; with stations it is a CSV with the values at "
              "each station. Both outputs are on by default and only the one that applies is written. The first run for a city "
              "downloads several tiles and can take 5-10 minutes (the progress bar stays still; watch the log); results are "
              "cached in ~/.lcz4r_cache/ucp, so repeated runs are fast.",
         params=[P("raster", "LCZ_MAP", "LCZ map", kw="lcz_map"),
                 P("vector", "STATIONS", "Stations (points, optional)", kw="stations", adapter="gdf", optional=True),
                 P("bool", "PROCESS_GHSL", "GHSL (built-up and population)", default=True, adv=True),
                 P("bool", "PROCESS_WUMPOD", "WUMPOD (building morphology)", default=True, adv=True),
                 P("bool", "PROCESS_VEGETATION", "Vegetation and canopy cover", default=True, adv=True),
                 P("bool", "PROCESS_DIRECTIONAL", "Directional parameters (street canyons)", default=True, adv=True)],
         fixed={"cache_dir": "~/.lcz4r_cache/ucp"},
         need_any_output=True,
         outputs=[O("OUTPUT", "UCP stack (when no stations are given)", "raster", "stack_path", optional=True, by_default=True,
                    only_if_not="STATIONS"),
                  O("TABLE", "Values at stations (CSV)", "table", "df_vars", optional=True, by_default=True,
                    only_if="STATIONS")]),

    # --------------------------------------------------- 4 remote sensing ----
    dict(func="lcz_get_lst", group=G4, title="Get land surface temperature (GOES / Sentinel-3 / Landsat)",
         help="Build a daily Land Surface Temperature (LST) stack from GOES, Sentinel-3 or Landsat, aligned to the LCZ grid. One band per date.",
         params=[LCZ_IN,
                 P("enum", "SOURCE", "Source", options=["goes", "sentinel3", "landsat", "both"], default="goes"),
                 P("string", "START_DATE", "Start date (YYYY-MM-DD)"),
                 P("string", "END_DATE", "End date (YYYY-MM-DD)"),
                 P("enum", "SATELLITE", "GOES satellite", options=["goes16", "goes17", "goes18"], default="goes16"),
                 P("number", "TARGET_HOUR", "Target hour (local solar, for GOES)", default=13.0),
                 P("enum", "UNITS", "Units", options=["C", "K"], default="C")],
         fixed={"isave": True},
         outputs=[O("OUTPUT", "LST stack", "raster", "path", bands_attr="dates")]),
    dict(func="lcz_get_planetary_computer", group=G4, title="Get Planetary Computer imagery",
         help="Download Sentinel-2, Landsat, land-cover, elevation and other layers from Microsoft Planetary Computer, aligned to the LCZ grid.",
         params=[LCZ_IN,
                 P("enum", "COLLECTION", "Collection", options=["sentinel-2-l2a", "landsat", "worldcover", "biodiversity",
                                                                 "landcover-cci", "elevation", "surface-water"],
                   default="sentinel-2-l2a"),
                 P("strlist", "ASSETS",
                   "Assets/bands (empty = defaults; Sentinel-2: B04,B03,B02,B08 + B11,B12 for SWIR; "
                   "Landsat: red,green,blue,nir08 + swir16,swir22)", optional=True),
                 P("string", "START_DATE", "Start date (YYYY-MM-DD)", optional=True),
                 P("string", "END_DATE", "End date (YYYY-MM-DD)", optional=True),
                 P("number", "MAX_CLOUD_COVER", "Max cloud cover (%)", default=30.0),
                 P("int", "MAX_ITEMS", "Max scenes", default=10, adv=True)],
         fixed={"isave": True},
         outputs=[O("OUTPUT", "Imagery stack", "raster", "path", bands_attr="bands")]),
    dict(func="lcz_get_indices", group=G4, title="Compute spectral indices",
         help="Vegetation, water, urban and soil indices from a Planetary Computer stack (56 available). "
              "Leave the selection empty to compute every index the stack's bands allow. "
              "With the default bands (red, green, blue, NIR) 28 indices work; indices that use short-wave infrared "
              "(NDBI, MNDWI, NDMI, BSI, BUI ...) need SWIR assets such as B11/B12 (Sentinel-2) or swir16/swir22 (Landsat) "
              "in Get Planetary Computer imagery, and LST needs a Landsat thermal band.",
         params=[P("raster", "STACK", "Imagery stack", kw="x"),
                 P("multienum", "INDICES", "Indices (none selected = every index the bands allow)", options=SPECTRAL_INDICES,
                   optional=True)],
         fixed={"isave": True},
         outputs=[O("OUTPUT", "Indices stack", "raster", "path", bands_attr="indices")]),
    dict(func="lcz_cal_indices", group=G4, title="Statistics of spectral indices per LCZ",
         help="Charts and summary statistics of each spectral index by LCZ class: box, bar, both, scatter, radar, "
              "correlation, effect size (Cohen's d) or all.",
         params=[P("raster", "LCZ_MAP", "LCZ map", kw="lcz_map"),
                 P("raster", "INDICES_X", "Indices stack", kw="indices_x"),
                 P("strlist", "INDICES", "Indices (empty = all)", optional=True),
                 P("enum", "PLOT_TYPE", "Chart type", options=["box", "bar", "both", "scatter", "radar", "correlation", "effect_size", "all"],
                   default="box"),
                 P("bool", "INCLUSIVE", "Use colour-blind palette", default=False, adv=True)] + FIGTXT,
         outputs=[tab(attr="df"), fig(attr="fig")]),

    # --------------------------------------------------------- 5 grids ----
    dict(func="lcz_get_meta_tree", group=G5, title="Get canopy height (Meta global tree height)",
         tags=["meta tree", "tree height", "canopy height", "vegetation"],
         help="Download the Meta/WRI global canopy-height map (tree height, CHM v2, CC BY 4.0) clipped to a city or polygon "
              "study area. Output: one-band GeoTIFF in EPSG:3857, tree height in metres, 255 = no data. "
              "Only the tiles that touch the study area are streamed.",
         params=[P("city_or_roi", "CITY", "City"),
                 P("number", "RES", "Resolution (m) (0 = native ~1.2 m: about 700 000 pixels per km\u00b2)", default=10.0,
                   adv=True, min=0, zero_null=True)],
         outputs=[O("OUTPUT", "Canopy height", "raster", ".")]),
    dict(func="lcz_grid_chirps", group=G5, title="CHIRPS rainfall on the LCZ grid",
         help="Download CHIRPS rainfall (monthly, daily or annual) and resample it onto the LCZ grid.",
         params=[LCZ_IN,
                 P("enum", "RESOLUTION", "Resolution", options=["monthly", "daily", "annual"], default="monthly"),
                 P("intlist", "YEARS", "Years (e.g. 2020,2021 or 2015-2020)"),
                 P("intlist", "MONTHS", "Months (empty = all)", optional=True),
                 P("enum", "RESAMPLING", "Resampling", options=RESAMPLING, default="average", adv=True)],
         fixed={"isave": True},
         outputs=[O("OUTPUT", "Rainfall stack", "raster", "path", bands_attr="bands")]),
    dict(func="lcz_grid_era5", group=G5, title="ERA5-Land daily on the LCZ grid (Latin America)",
         help="Download ERA5-Land daily climate variables for Latin America (no account needed) and align them to the LCZ grid.",
         params=[LCZ_IN,
                 P("intlist", "YEARS", "Years (e.g. 2020,2021 or 2015-2020)"),
                 P("intlist", "MONTHS", "Months (empty = all)", optional=True),
                 P("multienum", "VARS", "Variables", options=["t2m", "t2m_max", "t2m_min", "td2m", "u10", "v10", "sp", "tp"],
                   default=["t2m", "tp"]),
                 P("enum", "RESAMPLING", "Resampling", options=RESAMPLING, default="average", adv=True)],
         fixed={"isave": True},
         outputs=[O("OUTPUT", "ERA5 stack", "raster", "path", bands_attr="bands")]),
    dict(func="lcz_grid_era5_global", group=G5, title="ERA5-Land monthly on the LCZ grid (global, CDS API)",
         help="Download global ERA5-Land monthly means via the Copernicus CDS API (free account and API key "
              "required) and align them to the LCZ grid.",
         params=[LCZ_IN,
                 P("intlist", "YEARS", "Years (e.g. 2020,2021 or 2015-2020)"),
                 P("intlist", "MONTHS", "Months (empty = all)", optional=True),
                 P("multienum", "VARS", "Variables", options=["t2m", "td2m", "u10", "v10", "sp", "tp", "skt"],
                   default=["t2m", "tp"]),
                 P("auth", "CDS_AUTH", "CDS credentials (QGIS auth config, password = API key)", optional=True,
                   secrets=(("cds_key", "password"),)),
                 P("string", "CDS_URL", "CDS URL (empty = default)", kw="cds_url", optional=True, adv=True)],
         fixed={"isave": True},
         outputs=[O("OUTPUT", "ERA5 stack", "raster", "path", bands_attr="bands")]),
    dict(func="lcz_grid_pdsi", group=G5, title="Drought index (PDSI) on the LCZ grid",
         help="Download the monthly Palmer Drought Severity Index (PDSI) from TerraClimate and resample it onto the LCZ grid.",
         params=[LCZ_IN,
                 P("intlist", "YEARS", "Years", optional=True),
                 P("intlist", "MONTHS", "Months (empty = all)", optional=True),
                 P("enum", "RESAMPLING", "Resampling", options=RESAMPLING, default="average", adv=True)],
         fixed={"isave": True},
         outputs=[O("OUTPUT", "PDSI stack", "raster", "path", bands_attr="bands")]),
    dict(func="lcz_grid_pollution_ghap", group=G5, title="Air pollution (GHAP) on the LCZ grid",
         help="Download GHAP air-pollution layers (PM2.5, O3, CO) and align them to the LCZ grid. O3 and CO are annual only.",
         params=[LCZ_IN,
                 P("multienum", "POLLUTANTS", "Pollutants", options=["pm25", "no2", "o3", "co"], default=["pm25"]),
                 P("enum", "RESOLUTION", "Resolution (O3 and CO are annual only)", options=["monthly", "daily", "annual"], default="monthly"),
                 P("intlist", "YEARS", "Years", optional=True),
                 P("intlist", "MONTHS", "Months (empty = all)", optional=True),
                 P("enum", "RESAMPLING", "Resampling", options=RESAMPLING, default="average", adv=True)],
         fixed={"isave": True},
         outputs=[O("OUTPUT", "Pollution stack", "raster", "path", bands_attr="bands")]),
    dict(func="lcz_grid_pollution_merra2", group=G5, title="Air pollution (MERRA-2) on the LCZ grid",
         help="Download NASA MERRA-2 aerosol layers (PM2.5, AOD, SO2). Needs a QGIS auth config with your Earthdata login; SO2 is monthly only.",
         params=[LCZ_IN,
                 P("multienum", "POLLUTANTS", "Pollutants", options=["pm25", "aod", "so2"], default=["pm25", "aod"]),
                 P("enum", "RESOLUTION", "Resolution", options=["monthly", "daily"], default="monthly"),
                 P("intlist", "YEARS", "Years", optional=True),
                 P("intlist", "MONTHS", "Months (empty = all)", optional=True),
                 P("auth", "EARTHDATA_AUTH", "Earthdata credentials (QGIS auth config)", optional=True,
                   secrets=(("earthdata_user", "username"), ("earthdata_pass", "password"))),
                 P("enum", "RESAMPLING", "Resampling", options=RESAMPLING, default="average", adv=True)],
         fixed={"isave": True},
         outputs=[O("OUTPUT", "Pollution stack", "raster", "path", bands_attr="bands")]),
    dict(func="lcz_cal_indexes", group=G5, title="Statistics of a gridded stack per LCZ",
         help="Summarise any band of an LCZ-aligned gridded stack (rainfall, ERA5, PDSI, pollution, LST) by LCZ class (zonal statistics).",
         params=[LCZ_IN,
                 P("raster", "GRID_STACK", "Gridded stack", kw="grid_result", adapter="grid_result"),
                 P("string", "BAND", "Band (name, or number starting at 1; empty = all bands)", optional=True, index1=True),
                 P("string", "VARIABLE_NAME", "Variable label", optional=True),
                 P("string", "UNITS", "Units", optional=True),
                 P("bool", "INCLUSIVE", "Use colour-blind palette", default=False, adv=True),
                 P("enum", "STYLE", "Figure style", options=STYLES, default="default", adv=True)] + FIGDPI,
         outputs=[tab(attr="df"), fig(attr="fig")]),

    # -------------------------------------------------- 6 series / anomalies
    dict(func="lcz_ts", group=G6, title="LCZ time series",
         help="Plot a time series of station air temperature (or another variable) per LCZ class, from hourly to yearly averages.",
         params=[LCZ_IN, stations(),
                 P("enum", "TIME_FREQ", "Time frequency", options=TIME_FREQ, default="hour"),
                 P("enum", "BY", "Split by", options=BY, default="", optional=True),
                 P("enum", "PLOT_TYPE", "Chart type", options=["basic_line", "heatmap"], default="basic_line"),
                 P("enum", "PALETTE", "Line palette (MetBrewer)", options=METBREWER, default="VanGogh2", adv=True),
                 P("string", "XLAB", "X label", optional=True, adv=True),
                 P("string", "YLAB", "Y label", optional=True, adv=True)] + FIGTXT + TIMEF,
         outputs=[fig(), tab(override={"iplot": False}, optional=True)]),
    dict(func="lcz_anomaly", group=G6, title="Temperature anomalies per LCZ",
         help="Show how much each station and LCZ class differs from the network mean (anomaly).",
         params=[LCZ_IN, stations(),
                 P("enum", "PLOT_TYPE", "Chart type", options=["diverging_bar", "bar", "dot", "lollipop", "scatter"],
                   default="diverging_bar"),
                 P("enum", "BY", "Split by", options=BY, default="", optional=True),
                 P("bool", "INCLUSIVE", "Use colour-blind palette", default=False, adv=True)] + FIGTXT + TIMEF,
         outputs=[fig(), tab(override={"iplot": False}, optional=True)]),
    dict(func="lcz_anomaly_map", group=G6, title="Anomaly map (interpolated)",
         help="Interpolate station anomalies relative to the network mean into a multi-band raster aligned to the LCZ map.",
         params=[LCZ_IN, stations(),
                 P("number", "SP_RES", "Spatial resolution (m)", default=100.0),
                 P("enum", "TP_RES", "Temporal resolution", options=TP_RES, default="hour"),
                 P("enum", "BY", "Split by", options=BY, default="", optional=True),
                 P("enum", "METHOD", "Method", options=["krige", "rbf", "idw"], default="krige"),
                 P("enum", "VG_MODEL", "Variogram model", options=VG, default="Sph", adv=True),
                 P("bool", "LCZINTERP", "Use LCZ as drift", kw="LCZinterp", default=True, adv=True)] + TIMEF,
         fixed={"isave": True},
         outputs=[O("OUTPUT", "Anomaly raster", "raster", ".", template="x")]),

    # --------------------------------------------------------------- 7 UHI --
    dict(func="lcz_uhi_intensity", group=G7, title="Air UHI intensity",
         help="Air Urban Heat Island (UHI) intensity from stations: urban (LCZ 1–10) minus rural (LCZ 11–16) "
              "mean temperature, or manual station lists.",
         params=[LCZ_IN, stations(),
                 P("enum", "TIME_FREQ", "Time frequency", options=UHI_FREQ, default="hour"),
                 P("enum", "BY", "Split by", options=BY, default="", optional=True),
                 P("enum", "METHOD", "Urban/rural definition (LCZ 1–10 = urban, 11–16 = rural)", options=["LCZ", "manual"], default="LCZ"),
                 P("strlist", "T_URBAN", "Urban station ids (manual)", kw="T_urban", optional=True),
                 P("strlist", "T_RURAL", "Rural station ids (manual)", kw="T_rural", optional=True),
                 P("bool", "GROUP", "Group urban/rural in one panel", default=False, adv=True)] + FIGTXT + TIMEF,
         outputs=[fig(), tab(override={"iplot": False}, optional=True)]),
    dict(func="lcz_uhi_surface", group=G7, title="Surface UHI (LST-based)",
         help="Surface UHI (SUHI) from an LST stack: urban–rural, percentile, LCZ reference, UTFVI, hotspots, transect or persistence.",
         params=[P("raster", "LCZ_MAP", "LCZ map", kw="lcz_map", adapter="path_georef"),
                 P("raster", "LST", "LST stack", kw="lst_x"),
                 P("enum", "METHOD", "Method", options=["urban_rural", "percentile", "lcz", "utfvi", "hotspot", "transect",
                                                         "persistence", "all"], default="urban_rural"),
                 P("int", "REFERENCE_LCZ", "Reference LCZ (rural)", default=14),
                 P("number", "PERCENTILE", "Percentile", default=10.0, adv=True),
                 P("bool", "INCLUSIVE", "Use colour-blind palette", default=False, adv=True)] + FIGTXT,
         outputs=[tab(attr="df", optional=True), fig(attr="fig"),
                  O("OUTPUT", "SUHI raster", "raster", "array", template="lcz_map", optional=True)]),

    # ------------------------------------------------------- 8 interpolation
    dict(func="lcz_interp_map", group=G8, title="Interpolate air temperature (kriging / RBF / IDW)",
         help="Interpolate station air temperature (or another variable) onto a grid aligned to the LCZ map using kriging, RBF or IDW.",
         params=[LCZ_IN, stations(),
                 P("number", "SP_RES", "Spatial resolution (m)", default=100.0),
                 P("enum", "TP_RES", "Temporal resolution", options=TP_RES, default="hour"),
                 P("enum", "BY", "Split by", options=BY, default="", optional=True),
                 P("enum", "METHOD", "Method", options=["krige", "rbf", "idw"], default="krige"),
                 P("enum", "VG_MODEL", "Variogram model", options=VG, default="Sph", adv=True),
                 P("bool", "LCZINTERP", "Use LCZ as drift", kw="LCZinterp", default=True, adv=True)] + TIMEF,
         fixed={"isave": True},
         outputs=[O("OUTPUT", "Interpolated raster", "raster", ".", template="x")]),
    dict(func="lcz_interp_map_plus", group=G8, title="Interpolate with machine learning + UCP",
         help="Random Forest or OLS interpolation using Urban Canopy Parameters (UCP) as predictors; suited to sparse station networks.",
         params=[LCZ_IN, stations(),
                 P("enum", "ML_MODEL", "Model", options=["rf", "ols"], default="rf"),
                 P("number", "SP_RES", "Spatial resolution (m)", default=100.0),
                 P("enum", "TP_RES", "Temporal resolution", options=TP_RES, default="hour"),
                 P("enum", "BY", "Split by", options=BY, default="", optional=True),
                 P("strlist", "UCP_VARIABLES", "UCP variables (comma separated, e.g. lf, lp, hgt, tree; empty = all)",
                   optional=True),
                 P("int", "N_ESTIMATORS", "Trees (rf)", default=200, adv=True),
                 P("bool", "USE_PCA", "PCA on predictors", default=False, adv=True),
                 P("bool", "USE_LCZ_PARAMS", "Add LCZ parameters as predictors", default=False, adv=True),
                 P("bool", "PROCESS_GHSL", "GHSL (built-up and population)", default=True, adv=True),
                 P("bool", "PROCESS_WUMPOD", "WUMPOD (building morphology)", default=True, adv=True),
                 P("bool", "PROCESS_VEGETATION", "Vegetation and canopy cover", default=True, adv=True)] + TIMEF,
         fixed={"isave": True},
         outputs=[O("OUTPUT", "Interpolated raster", "raster", "path", template="x"),
                  O("UNCERTAINTY", "Uncertainty raster", "raster", "uncertainty_path", optional=True),
                  O("IMPORTANCE", "Feature importance (CSV)", "table", "feature_importance", optional=True)]),
    dict(func="lcz_interp_eval", group=G8, title="Evaluate interpolation (LOOCV / hold-out)",
         help="Cross-validate kriging, RBF or IDW interpolation (leave-one-out or hold-out) and report RMSE, MAE and residuals.",
         params=[LCZ_IN, stations(),
                 P("bool", "LOOCV", "Leave-one-out cross-validation", kw="LOOCV", default=True),
                 P("number", "SPLIT_RATIO", "Train ratio (hold-out)", default=0.8, adv=True),
                 P("number", "SP_RES", "Spatial resolution (m)", default=100.0),
                 P("enum", "TP_RES", "Temporal resolution", options=TP_RES, default="hour"),
                 P("enum", "VG_MODEL", "Variogram model", options=VG, default="Sph", adv=True),
                 P("bool", "LCZINTERP", "Use LCZ as drift", kw="LCZinterp", default=True, adv=True)] + TIMEF,
         outputs=[tab()]),
    dict(func="lcz_interp_eval_plus", group=G8, title="Evaluate ML interpolation",
         help="Cross-validate the machine-learning (Random Forest or OLS) + UCP interpolation and report RMSE, MAE and R².",
         params=[LCZ_IN, stations(),
                 P("enum", "ML_MODEL", "Model", options=["rf", "ols"], default="rf"),
                 P("bool", "LOOCV", "Leave-one-out cross-validation", kw="LOOCV", default=True),
                 P("number", "SP_RES", "Spatial resolution (m)", default=100.0),
                 P("enum", "TP_RES", "Temporal resolution", options=TP_RES, default="hour"),
                 P("int", "N_ESTIMATORS", "Trees (rf)", default=200, adv=True)] + TIMEF,
         outputs=[tab()]),
    dict(func="lcz_variogram", group=G8, title="Variogram",
         help="Compute the empirical semivariogram of station data and fit a theoretical model (Sph, Exp, Gau or Ste).",
         params=[LCZ_IN, stations(),
                 P("number", "SP_RES", "Spatial resolution (m)", default=100.0, adv=True),
                 P("enum", "MODEL", "Model", options=VG[:3], default="Sph"),
                 P("int", "N_LAGS", "Lags", default=20),
                 P("number", "MAX_DIST", "Max distance (m, 0 = auto)", default=0.0, adv=True, zero_none=True),
                 P("enum", "STYLE", "Figure style", options=STYLES, default="default", adv=True)] + FIGDPI + TIMEF,
         outputs=[tab(attr="df"), fig(attr="plot")]),
    dict(func="lcz_plot_interp", group=G8, title="Plot interpolated map",
         help="Cartographic map (scale bar, north arrow, units) of an interpolation raster.",
         params=[P("raster", "INTERP", "Interpolated raster", kw="x"),
                 P("enum", "PALETTE", "Palette (muted = diverging; high = viridis; viridi = cividis; deep = blues)",
                   options=INTERP_PALETTES, default="muted"),
                 P("string", "UNITS", "Units", optional=True),
                 P("bool", "FACET", "Facet bands", default=False, adv=True)] + FIGTXT,
         outputs=[fig()]),

    # ------------------------------------------------------------ 9 metrics
    dict(func="lcz_dtr", group=G9, title="Diurnal temperature range",
         help="Diurnal Temperature Range (DTR = daily Tmax − daily Tmin) per LCZ from station data.",
         params=[LCZ_IN, stations(),
                 P("enum", "TP_RES", "Temporal resolution", options=["day", "week", "month", "year"], default="day"),
                 P("enum", "BY", "Split by", options=BY, default="", optional=True),
                 P("bool", "INCLUSIVE", "Use colour-blind palette", default=False, adv=True),
                 P("enum", "STYLE", "Figure style", options=STYLES, default="default", adv=True)] + FIGDPI + TIMEF,
         outputs=[tab(attr="df"), fig(attr="plot")]),
    dict(func="lcz_degree_hours", group=G9, title="Degree hours (heating / cooling)",
         help="Cooling or heating degree-hours (CDH/HDH) per LCZ from station data, relative to a base temperature.",
         params=[LCZ_IN, stations(),
                 P("number", "BASE_TEMP", "Base temperature (C)", default=18.0),
                 P("enum", "DEGREE_TYPE", "Type", options=["cooling", "heating"], default="cooling"),
                 P("enum", "BY", "Split by", options=BY, default="", optional=True),
                 P("bool", "INCLUSIVE", "Use colour-blind palette", default=False, adv=True),
                 P("enum", "STYLE", "Figure style", options=STYLES, default="default", adv=True)] + FIGDPI + TIMEF,
         outputs=[tab(attr="df"), O("TOTAL", "Totals (CSV)", "table", "total", optional=True), fig(attr="plot")]),
    dict(func="lcz_utci", group=G9, title="Thermal comfort (UTCI)",
         help="Universal Thermal Climate Index (UTCI), a simplified thermal-comfort index from air temperature, "
              "wind, humidity and mean radiant temperature. Each input can be a raster or a constant.",
         params=[P("raster_or_number", "AIR_TEMP", "Air temperature (C)", kw="air_temp"),
                 P("raster_or_number", "WIND_SPEED", "Wind speed (m/s)", kw="wind_speed"),
                 P("raster_or_number", "RELATIVE_HUMIDITY", "Relative humidity (%)", kw="relative_humidity"),
                 P("raster_or_number", "MEAN_RADIANT_TEMP", "Mean radiant temperature (C, optional)",
                   kw="mean_radiant_temp", optional=True),
                 P("raster", "LCZ_MAP", "LCZ map (optional)", kw="lc_z", adapter="array", optional=True),
                 P("enum", "OUTPUT_TYPE", "Output", kw="output", options=["category", "index"], default="index"),
                 P("enum", "STYLE", "Figure style", options=STYLES, default="default", adv=True)] + FIGDPI,
         georef_from={"transform": ["air_temp", "wind_speed", "relative_humidity", "lc_z"],
                      "crs": ["air_temp", "wind_speed", "relative_humidity", "lc_z"]},
         outputs=[O("OUTPUT", "UTCI raster (needs a raster input)", "raster", "values", template="air_temp", optional=True), fig(attr="plot")]),
    dict(func="lcz_anthropogenic_heat", group=G9, title="Anthropogenic heat flux",
         help="Estimate anthropogenic heat flux (QF, W/m²) per pixel from LCZ classes (simple class values or detailed energy balance).",
         params=[P("raster", "LCZ_MAP", "LCZ map", kw="lcz_classes", adapter="array"),
                 P("enum", "METHOD", "Method", options=["simple", "detailed"], default="simple"),
                 P("enum", "STYLE", "Figure style", options=STYLES, default="default", adv=True)] + FIGDPI,
         georef_from={"transform": ["lcz_classes"], "crs": ["lcz_classes"]},
         outputs=[O("OUTPUT", "Heat flux raster", "raster", "array", template="lcz_classes"), fig(attr="plot")]),

    # ----------------------------------------------------------- 10 drought
    dict(func="lcz_climate_compute_spi", group=G9, title="SPI (Standardised Precipitation Index)",
         help="Compute the Standardised Precipitation Index (SPI) at one or more accumulation scales from a monthly rainfall table.",
         params=[P("table", "INPUT_TABLE", "Monthly observations table", kw="df"),
                 P("field", "RAIN_FIELD", "Rainfall field (mm)", kw="var", parent="INPUT_TABLE"),
                 P("intlist", "SCALES", "Scales (months)", default="1,3,6,12"),
                 P("string", "REF_START", "Reference start (YYYY-MM-DD)", optional=True, adv=True),
                 P("string", "REF_END", "Reference end (YYYY-MM-DD)", optional=True, adv=True),
                 P("int", "MIN_N", "Minimum observations", default=24, adv=True)],
         outputs=[tab("SPI table (CSV)")]),
    dict(func="lcz_climate_compute_spei", group=G9, title="SPEI (Standardised Precipitation-Evapotranspiration Index)",
         help="Compute the Standardised Precipitation–Evapotranspiration Index (SPEI) from monthly rainfall "
              "and PET (supplied or derived with Thornthwaite).",
         params=[P("table", "INPUT_TABLE", "Monthly observations table", kw="df"),
                 P("field", "RAIN_FIELD", "Rainfall field (mm)", kw="rain_var", parent="INPUT_TABLE"),
                 P("enum", "PET_METHOD", "PET method", options=["column", "thornthwaite"], default="column"),
                 P("field", "PET_FIELD", "PET field (mm)", kw="pet_var", parent="INPUT_TABLE", optional=True),
                 P("field", "TEMP_FIELD", "Temperature field (C)", kw="temp_var", parent="INPUT_TABLE", optional=True),
                 P("intlist", "SCALES", "Scales (months)", default="1,3,6,12"),
                 P("string", "REF_START", "Reference start (YYYY-MM-DD)", optional=True, adv=True),
                 P("string", "REF_END", "Reference end (YYYY-MM-DD)", optional=True, adv=True)],
         outputs=[tab("SPEI table (CSV)")]),
]


# ------------------------------------------------------ advanced parameters ----
# Every remaining LCZ4py argument worth exposing, kept in one place and shown under "Advanced parameters".
# Deliberately NOT exposed: lang/verbose (automatic), isave*/save_extension/output_dir (the runner writes the outputs),
# renderer/use_webgl/use_datashader/opacity/colorscale (interactive renderers only), iplot (handled per output),
# basemap_source/figsize (Python objects), rasters and params (dicts of arrays/values), transform/crs (taken from the raster).

def _cache(default_dir_note="empty = LCZ4py default"):
    return [P("bool", "CACHE", "Use disk cache (re-use earlier downloads)", default=True, adv=True),
            P("string", "CACHE_DIR", "Cache folder (%s)" % default_dir_note, kw="cache_dir", optional=True, adv=True)]


def _workers(kw="max_workers", key="MAX_WORKERS", default=0, label="Parallel workers (0 = automatic)"):
    return P("int", key, label, kw=kw, default=default, adv=True, min=0 if default == 0 else 1, zero_none=(default == 0))


def _jobs():
    return P("int", "N_JOBS", "Parallel jobs (-1 = all cores)", kw="n_jobs", default=-1, adv=True, min=-1)


def _qa(key, label, kw, **extra):  # optional advanced text
    return P("string", key, label, kw=kw, optional=True, adv=True, **extra)


_EVAL_PLUS_EXTRA = [
    P("number", "SPLIT_RATIO", "Train ratio (hold-out)", default=0.8, adv=True, min=0.1, max=0.95),
    P("enum", "BY", "Split by", options=BY, default="", optional=True, adv=True),
    P("strlist", "UCP_VARIABLES", "UCP variables (comma separated, e.g. lf, lp, hgt, tree; empty = all)", optional=True, adv=True),
    P("bool", "PROCESS_GHSL", "GHSL", default=True, adv=True),
    P("bool", "PROCESS_WUMPOD", "WUMPOD", default=True, adv=True),
    P("bool", "PROCESS_VEGETATION", "Vegetation", default=True, adv=True),
    P("int", "SEED", "Random seed", default=42, adv=True),
]

ADVANCED = {
    # 1 - maps
    "lcz_get_map": _cache("empty = ~/.lcz4r_cache") + [_workers()],
    "lcz_get_map_euro": _cache("empty = ~/.lcz4r_cache") + [_workers()],
    "lcz_get_map_usa": _cache("empty = ~/.lcz4r_cache") + [_workers()],
    "lcz_get_meta_tree": _cache("empty = ~/.lcz4r_cache"),
    "lcz_clear_cache": [P("string", "CACHE_DIR", "Cache folder (empty = ~/.lcz4r_cache)", kw="cache_dir", optional=True)],
    # 2 - visualisation
    "lcz_plot_map": [
        P("bool", "SHOW_LEGEND", "Show legend", default=True, adv=True),
        P("int", "MAX_PIXELS", "Down-sample above this many pixels", default=10000000, adv=True, min=10000),
        P("string", "BAND", "Band for multi-band rasters (number from 1, or band name; empty = first)",
          optional=True, adv=True, digits=True),
        _qa("ATTRIBUTION", "Attribution text", "attribution")],
    "lcz_cal_area": [
        P("bool", "SHOW_LEGEND", "Show legend", default=True, adv=True),
        P("string", "XLAB", "X axis label", default="LCZ code", adv=True),
        P("string", "YLAB", "Y axis label", default="Area [km\u00b2]", adv=True),
        _qa("SUBTITLE", "Subtitle", "subtitle"),
        P("int", "BAND", "Band holding the LCZ classes (from 1)", default=1, adv=True, min=1)],
    "lcz_plot_parameters": [
        _qa("SIZE_BY", "Scatter: third parameter controlling marker size", "size_by"),
        P("intlist", "LCZ_CLASSES", "Radar: restrict to these LCZ classes (e.g. 2,3,6)", optional=True, adv=True),
        P("bool", "NORMALIZE_RADAR", "Radar: normalise axes", default=True, adv=True),
        P("bool", "HAS_CLASS_BAND", "Band 1 is an LCZ-class band (off for index/imagery stacks)", default=True, adv=True),
        P("int", "MAX_PIXELS", "Down-sample above this many pixels", default=10000000, adv=True, min=10000),
        _qa("SUBTITLE", "Subtitle", "subtitle"),
        P("bool", "ADD_SCALEBAR", "Scale bar", default=True, adv=True),
        P("bool", "ADD_NORTH_ARROW", "North arrow", default=True, adv=True),
        P("int", "NCOLS", "Panels per row when faceted (0 = automatic)", default=0, adv=True, min=0, zero_none=True)],
    "plot_lcz_relationship": [
        P("bool", "ADD_REGRESSION", "Add regression line (scatter)", default=True, adv=True),
        P("enum", "RESAMPLING", "Resampling of the variable onto the LCZ grid", options=RESAMPLING, default="average", adv=True),
        P("int", "MAX_POINTS", "Max points drawn in scatter plots", default=20000, adv=True, min=100)],
    "plot_grid_only": [
        P("string", "EDGECOLOR", "Cell outline colour", default="black", adv=True),
        P("number", "LINEWIDTH", "Cell outline width", default=0.3, adv=True, min=0),
        P("number", "ALPHA", "Opacity (0-1)", default=0.7, adv=True, min=0, max=1),
        _qa("LEGEND_LABEL", "Legend title (default: the colour field)", "legend_label"),
        P("number", "VMIN", "Colour scale minimum", kw="vmin", optional=True, adv=True),
        P("number", "VMAX", "Colour scale maximum", kw="vmax", optional=True, adv=True),
        P("bool", "SHOW_AXES", "Show coordinate axes", default=False, adv=True),
        P("bool", "ADD_SCALEBAR", "Scale bar", default=True, adv=True),
        P("bool", "ADD_NORTH_ARROW", "North arrow", default=True, adv=True),
        _qa("ATTRIBUTION", "Attribution text", "attribution"),
        P("int", "BASEMAP_ZOOM", "Basemap zoom level (empty = automatic)", kw="basemap_zoom", optional=True, adv=True, min=1, max=22)],
    # 3 - parameters
    "lcz_get_parameters": [_workers()],
    "lcz_get_ucp": [_workers("n_workers", "N_WORKERS", label="Parallel workers (0 = automatic)"),
                    P("strlist", "VARIABLES", "Variables to process (comma separated, e.g. lf, lp, hgt, tree, urban_frc; empty = all)",
                    optional=True, adv=True),
                    P("strlist", "GHSL_TILES", "GHSL tile ids (comma separated, empty = automatic)", optional=True, adv=True)],
    # 4 - remote sensing
    "lcz_get_lst": _cache() + [_workers(default=8, label="Parallel downloads")],
    "lcz_get_planetary_computer": _cache() + [
        _workers(default=8, label="Parallel downloads"),
        _qa("COLLECTION_ID", "Any other Planetary Computer collection id (overrides Collection; then also fill Assets)", "collection"),
        _qa("CLOUD_COVER_PROPERTY", "STAC cloud-cover property (rarely needed)", "cloud_cover_property"),
        P("enum", "RESAMPLING", "Resampling (empty = automatic per collection)",
          options=["", "nearest", "bilinear", "cubic", "cubic_spline", "lanczos", "average"], default="", optional=True, adv=True)],
    "lcz_get_indices": [_workers()],
    "lcz_cal_indices": [
        P("string", "INDEX_X", "Scatter: X index (e.g. NDVI)", kw="index_x", optional=True),
        P("string", "INDEX_Y", "Scatter: Y index (e.g. NDBI)", kw="index_y", optional=True),
        _qa("SIZE_BY", "Scatter: third index controlling marker size", "size_by"),
        P("intlist", "LCZ_CLASSES", "Radar: restrict to these LCZ classes (e.g. 2,3,6)", optional=True, adv=True),
        P("bool", "NORMALIZE_RADAR", "Radar: normalise axes", default=True, adv=True),
        P("number", "CONFIDENCE", "Confidence level of bar-chart error bars", default=0.95, adv=True, min=0.5, max=0.999),
        _qa("SUBTITLE", "Subtitle", "subtitle"), _workers()],
    # 5 - gridded data
    "lcz_grid_chirps": _cache("empty = ~/.lcz4r_cache/grid/chirps") + [_workers()],
    "lcz_grid_era5": _cache("empty = ~/.lcz4r_cache/grid/era5") + [_workers()],
    "lcz_grid_era5_global": _cache("empty = ~/.lcz4r_cache/grid/era5_global") + [
        _workers(), P("enum", "RESAMPLING", "Resampling", options=RESAMPLING, default="average", adv=True)],
    "lcz_grid_pdsi": _cache("empty = ~/.lcz4r_cache/grid/pdsi") + [
        _workers(), P("enum", "SOURCE", "Data source", options=["terraclimate", "noaa_psl"], default="terraclimate", adv=True)],
    "lcz_grid_pollution_ghap": _cache("empty = ~/.lcz4r_cache/grid/ghap") + [_workers()],
    "lcz_grid_pollution_merra2": _cache("empty = ~/.lcz4r_cache/grid/merra2") + [
        _workers(), _qa("NETRC_PATH", "Path of a .netrc file with Earthdata login (instead of credentials)", "netrc_path")],
    "lcz_cal_indexes": [_workers()],
    # 6/7 - series, anomalies, UHI
    "lcz_ts": [P("string", "FACET_PLOT", "Heatmap facet column (e.g. lcz, station)", default="lcz", adv=True)],
    "lcz_anomaly_map": [_jobs(), _workers()],
    "lcz_uhi_intensity": [_qa("XLAB", "X axis label", "xlab"), _qa("YLAB", "Y axis label (urban)", "ylab"),
                          _qa("YLAB2", "Y axis label (rural, grouped plot)", "ylab2")],
    "lcz_uhi_surface": [
        P("int", "HOTSPOT_WINDOW", "Hotspot: window size in pixels (odd)", default=3, adv=True, min=3),
        P("number", "HOTSPOT_CONFIDENCE", "Hotspot: confidence level", default=0.95, adv=True, min=0.5, max=0.999),
        P("number", "PERSISTENCE_THRESHOLD", "Persistence: degrees above the rural reference", default=1.0, adv=True, min=0),
        P("int", "N_BINS", "Transect: distance bins", default=10, adv=True, min=2),
        P("int", "DATE_INDEX", "LST band for single-date methods (from 1; empty = most recent)", kw="date_index",
          optional=True, adv=True, min=1, index1=True)],
    # 8 - interpolation
    "lcz_interp_map": [_jobs(), _workers()],
    "lcz_interp_map_plus": [
        P("extent", "BBOX", "Crop to this extent (lon/lat)", kw="bbox", optional=True, adv=True),
        P("int", "MIN_SAMPLES", "Minimum stations per group to fit a model", default=3, adv=True, min=2),
        P("int", "N_PCA_COMPONENTS", "PCA components to keep (0 = all)", default=0, adv=True, min=0),
        P("bool", "PROCESS_DIRECTIONAL", "Directional parameters", default=False, adv=True), _jobs(), _workers()],
    "lcz_interp_eval": [P("int", "SEED", "Random seed", default=42, adv=True),
                        P("int", "N_NEIGHBORS", "Kriging neighbours", default=16, adv=True, min=3), _workers()],
    "lcz_interp_eval_plus": _EVAL_PLUS_EXTRA + [P("bool", "PROCESS_DIRECTIONAL", "Directional parameters", default=False, adv=True),
                                                 _jobs(), _workers()],
    "lcz_variogram": [_qa("UNITS", "Units of the variable (axis labels)", "units"), _workers()],
    "lcz_plot_interp": [
        P("enum", "DIRECTION", "Palette direction", options=["normal", "reversed"], default="normal", adv=True,
          map={"normal": 1, "reversed": -1}),
        P("enum", "SYMMETRIC", "Colour scale centred on zero", options=["auto", "yes", "no"], default="auto", adv=True,
          map={"auto": None, "yes": True, "no": False}),
        P("numpair", "PERCENTILE_CLIP", "Colour limits as percentiles (e.g. 2 and 98)", kw="percentile_clip", adv=True),
        P("bool", "ADD_SCALEBAR", "Scale bar", default=True, adv=True),
        P("bool", "ADD_NORTH_ARROW", "North arrow", default=True, adv=True), _workers()],
    # 9 - metrics, comfort, drought
    "lcz_dtr": [P("number", "SP_RES", "Spatial resolution (m)", default=100.0, adv=True, min=1)],
    "lcz_degree_hours": [P("number", "SP_RES", "Spatial resolution (m)", default=100.0, adv=True, min=1)],
    "lcz_climate_compute_spei": [P("int", "MIN_N", "Minimum observations", default=24, adv=True, min=2)],
}

# day / hour filters for every station-based tool (the other time filters live in TIMEF)
_DAYHOUR = [P("intlist", "DAY", "Filter: days of month (e.g. 1,15)", adv=True, optional=True),
            P("intlist", "HOUR", "Filter: hours (e.g. 12,13,14)", adv=True, optional=True)]
for _s in SPECS:
    _extra = list(ADVANCED.get(_s["func"], []))
    if any(p["key"] == "YEAR" for p in _s["params"]):
        _extra += _DAYHOUR
    _s["params"] = _s["params"] + _extra

_BAD_CHART = ("scatter", "radar", "correlation")
for _s in SPECS:  # a chart type that needs more inputs says so before running
    if _s["func"] == "lcz_plot_parameters":
        _s["requires"] = [{"when": "CHART_TYPE", "in": list(_BAD_CHART), "need": ["LCZ_REF"]},
                          {"when": "CHART_TYPE", "in": ["scatter"], "need": ["INDEX_X", "INDEX_Y"]}]
    elif _s["func"] == "lcz_cal_indices":
        _s["requires"] = [{"when": "PLOT_TYPE", "in": ["scatter"], "need": ["INDEX_X", "INDEX_Y"]}]
