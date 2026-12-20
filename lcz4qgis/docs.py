"""Plain-language documentation for every LCZ4QGIS tool.

This module is plain data so it can be imported by the QGIS plugin (Processing
help), by the Markdown generator (docs/ALGORITHMS.md) and by the test-suite
without QGIS, LCZ4py or network access.

For each LCZ4py function, DOCS holds:
  summary        one-sentence purpose in plain language
  when           when to use it and what it needs
  example_title  short scenario label
  example        ordered QGIS workflow steps
  result         what the tool produces and how to read it
  terms          keys of GLOSSARY explained on this tool's help page
  related        other LCZ4QGIS functions that naturally come next
  links          extra authoritative sources (source code and tutorials are
                 added automatically from SOURCES and TUTORIALS)
"""
from __future__ import annotations

try:
    from . import specdocs
except ImportError:  # imported as a top-level module by tools/build_docs.py and tests
    import specdocs

LCZ4PY_REPO = "https://github.com/ByMaxAnjos/LCZ4py"
_BLOB = LCZ4PY_REPO + "/blob/main/"
_COLAB = "https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/"
_EXAMPLE_DATA = LCZ4PY_REPO + "/blob/main/lcz_data_berlin.csv"
_WUDAPT = "https://www.wudapt.org/"
_STEWART = "https://doi.org/10.1175/BAMS-D-11-00019.1"
_LCZ4R_PAPER = "https://www.nature.com/articles/s41598-025-92000-0"
_PC_DATASETS = "https://planetarycomputer.microsoft.com/dataset/"
_CHIRPS = "https://www.chc.ucsb.edu/data/chirps"
_CDS_HOWTO = "https://cds.climate.copernicus.eu/how-to-api"
_EARTHDATA = "https://urs.earthdata.nasa.gov/"
# --------------------------------------------------------------------------
# Glossary (keys are reused by DOCS[*]["terms"] and in the Markdown guide)
# --------------------------------------------------------------------------
GLOSSARY = {
    "Air temperature": "Air temperature (canopy-layer) — the temperature measured by weather stations about 2 m above the ground. It is different from satellite land surface temperature.",
    "Anomaly": "Anomaly — the difference between a value and a reference. Here, a station's mean temperature minus the network mean: positive is warmer than average, negative is cooler.",
    "Anthropogenic heat flux": "Anthropogenic heat flux (QF) — heat released by human activity (traffic, buildings, industry, metabolism), in watts per square metre (W/m²).",
    "AOD": "Aerosol Optical Depth (AOD) — a unitless measure of how much sunlight aerosols absorb or scatter in the atmosphere. Higher values mean more haze or smoke.",
    "BSF": "Building Surface Fraction (BSF) — the share of ground covered by buildings (0–1).",
    "Cache": "Cache — local copies of downloaded data kept so the next run is faster. LCZ4py stores its cache in ~/.lcz4r_cache.",
    "CDS API": "Copernicus Climate Data Store (CDS) API — the free service used to download ERA5 data. It needs a free account and an API key from the CDS website.",
    "CHIRPS": "CHIRPS — Climate Hazards Group InfraRed Precipitation with Station data, a quasi-global rainfall dataset at about 5.5 km resolution.",
    "CHM": "Canopy Height Model (CHM) — vegetation height above the ground, in metres, usually derived from satellite or airborne lidar.",
    "COG": "Cloud-Optimized GeoTIFF (COG) — a GeoTIFF arranged so a server can send only the pixels for your study area, without downloading the whole file.",
    "Colour-blind palette": "Colour-blind palette — an alternative set of LCZ colours designed to stay distinguishable with red–green colour-vision deficiency. It preserves the same class order as the standard palette.",
    "Confidence interval": "Confidence interval — a range around an estimate (for example a class mean) that expresses how uncertain it is. A 95% interval is the usual choice.",
    "CONUS": "CONUS — the contiguous United States, the 48 adjoining states. Alaska, Hawaii and overseas territories are outside this map.",
    "CRS": "Coordinate Reference System (CRS) — the rules that connect raster or vector coordinates to locations on the Earth. Output grids inherit the LCZ map's CRS unless stated otherwise.",
    "Degree hours": "Cooling or heating degree hours (CDH/HDH) — accumulated temperature above (cooling) or below (heating) a base temperature, in °C·h. With hourly data, CDH = sum of max(0, T − base) and HDH = sum of max(0, base − T).",
    "DTR": "Diurnal Temperature Range (DTR) — the difference between the daily maximum and daily minimum air temperature (Tmax − Tmin), in °C.",
    "Earthdata Login": "Earthdata Login — NASA's free single sign-on account, required for MERRA-2 downloads.",
    "ERA5-Land": "ERA5-Land — a ECMWF reanalysis of land-surface climate at about 9–11 km. LCZ4py offers daily data for Latin America and monthly means globally. Variable codes: t2m (2 m air temperature), t2m_max/t2m_min (daily extremes, Latin America only), td2m (2 m dewpoint), u10/v10 (10 m wind components), sp (surface pressure), tp (total precipitation).",
    "External Drift Kriging": "External Drift Kriging — kriging that uses an auxiliary map (here, LCZ class) as a large-scale trend, while station data correct the local values. It can work well when stations are sparse but LCZ explains part of the pattern.",
    "Factsheet": "Factsheet — the public page and GeoTIFF produced by the WUDAPT LCZ Generator for one submission. Its web address contains the submission ID.",
    "GeoTIFF": "GeoTIFF — a TIFF image that also stores its map projection and pixel coordinates, so GIS software can place it in space.",
    "GHAP": "GHAP — Global High Air Pollutants, a high-resolution global air-quality dataset distributed through Zenodo.",
    "GHSL": "GHSL — Global Human Settlement Layer, European Commission JRC datasets describing built-up surface, building height and volume, and population.",
    "GOES": "GOES — the US geostationary weather satellite series. Its land-surface temperature product covers the Americas with high time frequency.",
    "Hotspot (Getis-Ord Gi*)": "Getis-Ord Gi* — a local spatial statistic that flags clusters of unusually high values (hot spots) or low values (cold spots) compared with their neighbours, at a chosen confidence level.",
    "HRE": "Height of Roughness Elements (HRE) — the mean height of obstacles such as buildings and trees that slow the wind near the ground, in metres.",
    "IDW": "Inverse Distance Weighting (IDW) — interpolation that gives each station a weight proportional to the inverse of its distance to the prediction point. It is fast and deterministic but does not model spatial correlation.",
    "ISF": "Impervious Surface Fraction (ISF) — the share of sealed ground (roofs, roads, pavement; 0–1).",
    "Kriging": "Kriging — a geostatistical interpolation method that uses a variogram to weight nearby stations by spatial correlation. Ordinary kriging estimates the local mean from the stations; external-drift kriging adds LCZ class as a trend.",
    "LCZ": "Local Climate Zone (LCZ) — a land-cover and urban-form class from the Stewart & Oke (2012) scheme. Built types are LCZ 1–10; natural cover types are LCZ 11–17 (also written A–G).",
    "LCZ Generator": "LCZ Generator — the free WUDAPT web application that turns training areas into a peer-reviewable LCZ map and factsheet (https://lcz-generator.rub.de).",
    "LCZ map": "LCZ map — a GeoTIFF whose pixel values are LCZ class codes 1–17. Value 0 means no data. LCZ4QGIS writes it with the official LCZ colour table.",
    "Landsat": "Landsat — the NASA/USGS Earth-observation satellite series. Its optical bands are 30 m; thermal data are about 100 m; one satellite revisits every 16 days.",
    "LOOCV": "Leave-One-Out Cross-Validation (LOOCV) — each station is predicted from all remaining stations in turn. The differences between observed and predicted values estimate the interpolation error.",
    "LST": "Land Surface Temperature (LST) — the temperature of the ground, roofs or water surface measured by a satellite, in °C or K. It is not the same as the air temperature measured at 2 m by a weather station.",
    "MAE": "Mean Absolute Error (MAE) — the average size of prediction errors, in the same units as the variable. Lower is better.",
    "Mean radiant temperature": "Mean radiant temperature (Tmrt) — the uniform surface temperature that would give a person the same radiant heat load as the actual surroundings (sun, sky, buildings), in °C.",
    "MERRA-2": "MERRA-2 — NASA's Modern-Era Retrospective analysis for Research and Applications, Version 2, a global reanalysis that includes aerosol fields.",
    "NDBI": "Normalized Difference Built-up Index (NDBI) — a spectral index that highlights built-up and impervious surfaces; higher values usually mean more construction.",
    "NDVI": "Normalized Difference Vegetation Index (NDVI) — a spectral index of vegetation greenness and vigour, typically between −1 and +1. Higher values mean denser, healthier vegetation.",
    "NDWI": "Normalized Difference Water Index (NDWI) — a spectral index that highlights open water. LCZ4py also offers the modified version MNDWI, which usually separates water from built-up land better.",
    "OLS": "Ordinary Least Squares (OLS) — a linear regression model. It is fast and easy to interpret, but it can only capture linear relationships between predictors and the target.",
    "PCA": "Principal Component Analysis (PCA) — a technique that replaces many correlated predictors with a smaller number of uncorrelated components.",
    "PDSI": "Palmer Drought Severity Index (PDSI) — a soil-moisture drought index. Negative values mean drier than normal; roughly −2 to −4 is drought and below −4 is extreme drought. Positive values mean wet conditions.",
    "Percentile": "Percentile — the value below which a given share of observations falls. For example, the 10th percentile of rural LST is the cool end of the rural distribution.",
    "PET": "Potential Evapotranspiration (PET) — the atmospheric demand for water loss through evaporation and plant transpiration, in millimetres. It is the water-demand term in SPEI.",
    "Planetary Computer": "Microsoft Planetary Computer — a cloud platform that hosts open geospatial datasets (Sentinel-2, Landsat, land cover, elevation) searchable through a STAC catalogue, without an API key.",
    "PM2.5": "PM2.5 — fine particulate matter with a diameter of 2.5 micrometres or less, in micrograms per cubic metre (µg/m³).",
    "Random Forest": "Random Forest — an ensemble of decision trees. It captures non-linear relationships, resists outliers and can rank which predictors matter most; the spread of its trees gives a prediction uncertainty.",
    "RBF": "Radial Basis Function (RBF) interpolation — fits a smooth mathematical surface through the station values. It needs no variogram and works well with roughly 10–200 stations.",
    "Reference LCZ": "Reference LCZ — the class used as the rural baseline in a comparison. LCZ 14 (low plants) is the LCZ4py default; confirm it matches your study area.",
    "Reference period": "Reference period — the baseline years used to fit a drought or climate index. Indices are comparable only when computed against the same reference period; WMO recommends at least 30 years when available.",
    "Reanalysis": "Reanalysis — a gridded climate record produced by running a weather model constrained by many observations. It fills gaps in space and time but is a model product, not a direct measurement at your station.",
    "Resampling": "Resampling — how data on a coarse grid are converted to the finer LCZ grid. Average is the default for continuous variables, bilinear smooths, and nearest keeps categorical codes unchanged.",
    "RMSE": "Root Mean Square Error (RMSE) — a typical prediction error in the variable's units. It penalises large errors more than MAE; lower is better.",
    "ROI": "Region of interest (ROI) — the area you want to study, supplied as a polygon layer (or selected features) instead of a city name.",
    "Station data": "Station data — a point layer or table of observations. Each row needs a date/time, the measured value, a station ID and coordinates (point geometry, or latitude and longitude fields).",
    "STAC": "SpatioTemporal Asset Catalog (STAC) — a standard way to search satellite scenes by place, date, collection and cloud cover. Planetary Computer uses STAC.",
    "SUHI": "Surface Urban Heat Island (SUHI) — the urban–rural temperature contrast measured from satellite land surface temperature. It is a different quantity from the canopy-layer UHI measured with station air temperature.",
    "SVF": "Sky View Factor (SVF) — the fraction of the sky hemisphere visible from a point at ground level. 0 means the sky is fully blocked by buildings or trees; 1 means open sky.",
    "Sentinel-2": "Sentinel-2 — ESA's optical satellite mission with 10–60 m bands and a revisit of about 5 days at the equator.",
    "Sentinel-3": "Sentinel-3 — ESA's satellite mission carrying the SLSTR thermal sensor, which provides near-daily land surface temperature at about 1 km resolution.",
    "SPEI": "Standardised Precipitation–Evapotranspiration Index (SPEI) — a drought index that compares precipitation minus potential evapotranspiration with a long-term reference. Negative values mean water deficit.",
    "SPI": "Standardised Precipitation Index (SPI) — a precipitation-only drought index in standard deviations from a long-term reference. Negative values mean drier than normal; −1 or below is usually read as dry.",
    "TerraClimate": "TerraClimate — a monthly global climate and water-balance dataset at about 4 km resolution, produced by the Climatology Lab (Abatzoglou et al. 2018).",
    "UCP": "Urban Canopy Parameters (UCP) — measurable descriptors of urban form and cover, such as building height and fraction, vegetation cover and surface roughness. They help explain why LCZ classes behave differently.",
    "UHI": "Urban Heat Island (UHI) — the warmth of an urban area relative to its rural surroundings. Air UHI uses station air temperature; surface UHI uses satellite LST.",
    "UTCI": "Universal Thermal Climate Index (UTCI) — an equivalent temperature (°C) that combines air temperature, wind speed, humidity and mean radiant temperature to describe human thermal stress.",
    "UTFVI": "Urban Thermal Field Variance Index (UTFVI) — (LST − mean LST) / mean LST, calculated in Kelvin and grouped into thermal comfort classes. It is used to map the urban thermal environment.",
    "Variogram": "Variogram — a plot and model of how quickly values become less similar as the distance between stations increases. The fitted model (Spherical, Exponential, Gaussian or Stable) feeds kriging weights.",
    "Web basemap": "Web basemap — background map tiles (for example OpenStreetMap or CARTO) downloaded from the internet and placed under your data. It needs an internet connection and is only a visual reference.",
    "WUDAPT": "WUDAPT — World Urban Database and Access Portal Tools, the international community programme behind the LCZ scheme, training data and LCZ Generator.",
    "WUMPOD": "WUMPOD — building-morphology layers (building fraction, height, length, land cover) from Patel and Roth, distributed through Zenodo and used for urban canopy parameters.",
    "Zonal statistics": "Zonal statistics — summary statistics (mean, median, minimum, maximum, spread) of raster values calculated inside each class or zone, here each LCZ class or each station neighbourhood.",
}

# --------------------------------------------------------------------------
# Source file and tutorial notebook for each function
# --------------------------------------------------------------------------
SOURCES = {
    "lcz_get_map": "general/lcz_get_map.py",
    "lcz_get_map_euro": "general/lcz_get_map_euro.py",
    "lcz_get_map_usa": "general/lcz_get_map_usa.py",
    "lcz_get_map_generator": "general/lcz_get_map_generator.py",
    "lcz_get_meta_tree": "general/lcz_get_meta_tree.py",
    "lcz_clear_cache": "general/lcz_get_map.py",
    "lcz_plot_map": "general/lcz_plot_map.py",
    "lcz_cal_area": "general/lcz_cal_area.py",
    "lcz_plot_parameters": "general/lcz_plot_parameters.py",
    "plot_lcz_relationship": "general/plot_lcz_relationship.py",
    "plot_grid_only": "general/plot_grid_only.py",
    "lcz_get_parameters": "general/lcz_get_parameters.py",
    "lcz_get_ucp": "general/lcz_get_ucp.py",
    "lcz_get_lst": "general/lcz_get_lst.py",
    "lcz_get_planetary_computer": "general/lcz_get_planetary_computer.py",
    "lcz_get_indices": "general/lcz_get_indices.py",
    "lcz_cal_indices": "general/lcz_cal_indices.py",
    "lcz_grid_chirps": "general/lcz_grid_chirps.py",
    "lcz_grid_era5": "general/lcz_grid_era5.py",
    "lcz_grid_era5_global": "general/lcz_grid_era5_global.py",
    "lcz_grid_pdsi": "general/lcz_grid_pdsi.py",
    "lcz_grid_pollution_ghap": "general/lcz_grid_pollution_ghap.py",
    "lcz_grid_pollution_merra2": "general/lcz_grid_pollution_merra2.py",
    "lcz_cal_indexes": "general/lcz_cal_indexes.py",
    "lcz_ts": "local/lcz_ts.py",
    "lcz_anomaly": "local/lcz_anomaly.py",
    "lcz_anomaly_map": "local/lcz_anomaly_map.py",
    "lcz_uhi_intensity": "local/lcz_uhi_intensity.py",
    "lcz_uhi_surface": "local/lcz_uhi_surface.py",
    "lcz_interp_map": "local/lcz_interp_map.py",
    "lcz_interp_map_plus": "local/lcz_interp_map_plus.py",
    "lcz_interp_eval": "local/lcz_interp_eval.py",
    "lcz_interp_eval_plus": "local/lcz_interp_map_plus.py",
    "lcz_variogram": "local/lcz_variogram.py",
    "lcz_plot_interp": "local/lcz_plot_interp.py",
    "lcz_dtr": "local/lcz_temporal.py",
    "lcz_degree_hours": "local/lcz_temporal.py",
    "lcz_utci": "local/lcz_thermal.py",
    "lcz_anthropogenic_heat": "local/lcz_thermal.py",
    "lcz_climate_compute_spi": "local/lcz_climate_compute_spi.py",
    "lcz_climate_compute_spei": "local/lcz_climate_compute_spei.py",
}

TUTORIALS = {
    "lcz_get_map": "general/01_map_acquisition",
    "lcz_get_map_euro": "general/01_map_acquisition",
    "lcz_get_map_usa": "general/01_map_acquisition",
    "lcz_get_map_generator": "general/01_map_acquisition",
    "lcz_get_meta_tree": "general/06_urban_canopy_parameters",
    "lcz_clear_cache": "general/01_map_acquisition",
    "lcz_plot_map": "general/02_visualization_area_stats",
    "lcz_cal_area": "general/02_visualization_area_stats",
    "lcz_plot_parameters": "general/03_morphological_parameters",
    "plot_lcz_relationship": "general/07_gridded_climate_environment",
    "plot_grid_only": "general/07_gridded_climate_environment",
    "lcz_get_parameters": "general/03_morphological_parameters",
    "lcz_get_ucp": "general/06_urban_canopy_parameters",
    "lcz_get_lst": "general/04_remote_sensing_lst_pc",
    "lcz_get_planetary_computer": "general/04_remote_sensing_lst_pc",
    "lcz_get_indices": "general/05_spectral_indices",
    "lcz_cal_indices": "general/05_spectral_indices",
    "lcz_grid_chirps": "general/07_gridded_climate_environment",
    "lcz_grid_era5": "general/07_gridded_climate_environment",
    "lcz_grid_era5_global": "general/07_gridded_climate_environment",
    "lcz_grid_pdsi": "general/07_gridded_climate_environment",
    "lcz_grid_pollution_ghap": "general/07_gridded_climate_environment",
    "lcz_grid_pollution_merra2": "general/07_gridded_climate_environment",
    "lcz_cal_indexes": "general/07_gridded_climate_environment",
    "lcz_ts": "local/01_lcz_time_series",
    "lcz_anomaly": "local/02_temperature_anomalies",
    "lcz_anomaly_map": "local/02_temperature_anomalies",
    "lcz_uhi_intensity": "local/03_urban_heat_island",
    "lcz_uhi_surface": "local/03_urban_heat_island",
    "lcz_interp_map": "local/04_spatial_interpolation_geostats",
    "lcz_interp_map_plus": "local/05_ml_interpolation_ucp",
    "lcz_interp_eval": "local/04_spatial_interpolation_geostats",
    "lcz_interp_eval_plus": "local/05_ml_interpolation_ucp",
    "lcz_variogram": "local/04_spatial_interpolation_geostats",
    "lcz_plot_interp": "local/04_spatial_interpolation_geostats",
    "lcz_dtr": "local/06_temporal_climate_metrics",
    "lcz_degree_hours": "local/06_temporal_climate_metrics",
    "lcz_utci": "local/07_thermal_comfort_anthropogenic_heat",
    "lcz_anthropogenic_heat": "local/07_thermal_comfort_anthropogenic_heat",
    "lcz_climate_compute_spi": "local/08_drought_indices_spi_spei",
    "lcz_climate_compute_spei": "local/08_drought_indices_spi_spei",
}


# --------------------------------------------------------------------------
# Per-function documentation
# --------------------------------------------------------------------------
DOCS = {
    # ---------------------------------------------------------- 1. LCZ maps
    "lcz_get_map": {
        "summary": "Downloads the global LCZ map and clips it to a city name or a polygon study area.",
        "when": "Use this first when you do not have an LCZ map yet. You need an internet connection and either a city name (resolved by OpenStreetMap) or a polygon layer. Provide one of the two, never both.",
        "example_title": "Create an LCZ map for Berlin",
        "example": [
            "In City, type Berlin (or a name with country, such as São Paulo, Brazil).",
            "Leave the area-of-interest field empty. To clip to your own boundary instead, load a polygon layer there and leave City empty.",
            "Choose an output path for LCZ map and click Run.",
        ],
        "result": "A single-band GeoTIFF with LCZ classes 1–17 (0 = no data), already coloured with the LCZ palette. Only the pixels covering your area are downloaded, so the global file is not saved to your disk.",
        "terms": ["LCZ", "LCZ map", "GeoTIFF", "COG", "ROI"],
        "related": ["lcz_plot_map", "lcz_cal_area", "lcz_get_parameters"],
        "links": [
            ("WUDAPT — LCZ scheme", _WUDAPT),
            ("Global LCZ map archive (Zenodo)", "https://zenodo.org/records/8419340"),
            ("Stewart & Oke (2012), the LCZ scheme", _STEWART),
        ],
    },
    "lcz_get_map_euro": {
        "summary": "Downloads the European LCZ map at 100 m resolution and clips it to your city or polygon.",
        "when": "Use this for study areas inside Europe when you want the regional European map instead of the global one. For areas outside Europe, use Get LCZ map (global).",
        "example_title": "Map a European city",
        "example": [
            "In City, type Paris (or another European city).",
            "Leave the area-of-interest field empty, or provide a polygon layer covering a European area and leave City empty.",
            "Set the output path for LCZ map and click Run.",
        ],
        "result": "A clipped GeoTIFF with LCZ classes 1–17 (0 = no data). If the study area falls outside the European map, the tool stops and asks you to use the global map instead.",
        "terms": ["LCZ map", "GeoTIFF", "ROI"],
        "related": ["lcz_plot_map", "lcz_cal_area", "lcz_get_parameters"],
        "links": [
            ("European LCZ map archive (Zenodo)", "https://zenodo.org/records/10835692"),
            ("WUDAPT — LCZ scheme", _WUDAPT),
        ],
    },
    "lcz_get_map_usa": {
        "summary": "Downloads the LCZ map for the contiguous United States (CONUS) and clips it to your city or polygon.",
        "when": "Use this only for study areas in the contiguous 48 states. Alaska, Hawaii and other regions need Get LCZ map (global).",
        "example_title": "Map a city in the contiguous USA",
        "example": [
            "In City, type Chicago (or another city in the contiguous USA).",
            "Leave the area-of-interest field empty, or use a polygon layer inside CONUS and leave City empty.",
            "Set the output path for LCZ map and click Run.",
        ],
        "result": "A clipped GeoTIFF with LCZ classes 1–17 (0 = no data). Areas outside CONUS are rejected with a message pointing to the global map.",
        "terms": ["CONUS", "LCZ map", "ROI", "GeoTIFF"],
        "related": ["lcz_plot_map", "lcz_cal_area", "lcz_get_map"],
        "links": [
            ("CONUS LCZ map archive (Zenodo)", "https://zenodo.org/records/10835692"),
            ("WUDAPT — LCZ scheme", _WUDAPT),
        ],
    },
    "lcz_get_map_generator": {
        "summary": "Downloads an LCZ map that you created in the WUDAPT LCZ Generator, using its factsheet ID, or the example map built into LCZ4py when the ID is empty.",
        "when": "Use this when you have already submitted training areas to the LCZ Generator and want the resulting map in QGIS. The ID is the long code in the factsheet web address. Leave LCZ Generator id empty to download the example map built into LCZ4py as a quick test.",
        "example_title": "Bring your LCZ Generator map into QGIS",
        "example": [
            "Open your map on lcz-generator.rub.de/factsheets/ and copy the ID from the address, or leave LCZ Generator id empty for the built-in example.",
            "Paste the ID into LCZ Generator id. Leave Band as lczFilter to use the filtered map, or set it to lcz for the unfiltered band.",
            "Set the output path for LCZ map and click Run.",
        ],
        "result": "A single-band GeoTIFF with LCZ classes 1–17 (0 = no data), ready for plotting and analysis. The default lczFilter band removes isolated pixels; lcz keeps the original classification.",
        "terms": ["LCZ Generator", "WUDAPT", "Factsheet", "LCZ map"],
        "related": ["lcz_plot_map", "lcz_cal_area", "lcz_get_parameters"],
        "links": [
            ("LCZ Generator", "https://lcz-generator.rub.de/"),
            ("LCZ Generator factsheets", "https://lcz-generator.rub.de/factsheets/"),
            ("Demuzere et al. (2021), LCZ Generator paper", "https://doi.org/10.3389/fenvs.2021.637455"),
        ],
    },
    "lcz_get_meta_tree": {
        "summary": "Downloads the Meta/WRI global canopy-height map (CHM v2) clipped to your city or polygon.",
        "when": "Use this when you need vegetation height as an environmental covariate, for example to compare tree cover across LCZ classes. It is not an LCZ map. The default 10 m resolution is a practical balance; set Resolution (m) to 0 under Advanced parameters to keep the native ~1.2 m, which produces very large files (about 700 000 pixels per km\u00b2). The output is in EPSG:3857 (Web Mercator), and results are cached so a repeated request for the same area and resolution is instant.",
        "example_title": "Get canopy height for a city",
        "example": [
            "In City, type Juiz de Fora and leave the area-of-interest field empty.",
            "Keep Resolution (m) at 10 (or raise it to 20 for a lighter file).",
            "Set the output path for Canopy height and click Run.",
        ],
        "result": "A GeoTIFF of canopy height in metres (255 = no data), aligned to your study area. Use it with Plot LCZ vs. continuous variable to compare vegetation height between LCZ classes.",
        "terms": ["CHM", "GeoTIFF", "ROI", "LCZ map"],
        "related": ["plot_lcz_relationship", "lcz_get_ucp", "lcz_get_parameters"],
        "links": [
            ("Meta/WRI Canopy Height Map v2 (AWS Open Data)", "https://registry.opendata.aws/dataforgood-fb-forestsv2/"),
        ],
    },
    "lcz_clear_cache": {
        "summary": "Deletes the local LCZ4py cache of geocoded boundaries and clipped rasters.",
        "when": "Use this when a cached study-area boundary or clipped map seems outdated, or when you want to force a city map to be downloaded again. It does not change your settings, saved LCZ maps or results, and it takes no inputs.",
        "example_title": "Force a fresh download of a city map",
        "example": [
            "Make sure the outputs you want to keep are saved in your project folder, not only in the cache.",
            "Run Clear LCZ4py cache with no inputs.",
        ],
        "result": "The study_area_* and clipped_* files in the root of ~/.lcz4r_cache are removed. Other caches (LST stacks, gridded data, UCP) are not removed by this tool; delete those files or subfolders by hand if needed. The next map download needs internet access and may take longer than a cached run.",
        "terms": ["Cache"],
        "related": ["lcz_get_map", "lcz_get_lst", "lcz_grid_chirps"],
        "links": [
            ("LCZ4py repository", LCZ4PY_REPO),
        ],
    },

    # ---------------------------------------------- 2. Visualisation / area
    "lcz_plot_map": {
        "summary": "Creates a publication-ready map of an LCZ raster, or of a continuous stack such as LST, with legend and cartographic elements.",
        "when": "Use this after obtaining an LCZ map (or an LST stack) when you need a clean figure for a report or paper. Data type Auto recognises LCZ class codes and float stacks; override it only if detection is wrong.",
        "example_title": "Make a journal-style map of Berlin",
        "example": [
            "Connect your Berlin LCZ map to LCZ map.",
            "Keep Data type as auto, Scale bar and North arrow on, and tick Use colour-blind palette if the figure will be printed or read under colour-vision deficiency.",
            "Open Title and type Local Climate Zones of Berlin; in the advanced parameters set Figure style to nature and Print resolution (DPI) to 600 for print (default 300 DPI).",
            "Choose a path for Figure (PNG) and click Run.",
        ],
        "result": "A high-resolution figure with the LCZ legend, title and cartographic elements. The PNG keeps the selected resolution (300 DPI by default, up to 1200 DPI) at the style's physical size. Scale bar and north arrow need a projected CRS; geographic layers (latitude/longitude) skip the scale bar automatically. Float stacks show a continuous colour bar instead of the class legend.",
        "terms": ["LCZ map", "LST", "Colour-blind palette", "CRS"],
        "related": ["lcz_cal_area", "lcz_get_parameters", "lcz_plot_parameters"],
        "links": [
            ("Anjos et al. (2025), LCZ4r / LCZ4py workflow paper", _LCZ4R_PAPER),
            ("Stewart & Oke (2012), the LCZ scheme", _STEWART),
        ],
    },
    "lcz_cal_area": {
        "summary": "Calculates the area and percentage share of each LCZ class and draws a bar, pie, donut, sunburst or treemap chart.",
        "when": "Use this to describe how much of a city or neighbourhood belongs to each LCZ class. It needs an LCZ map; no station data are involved. Bar charts compare classes most precisely; pie and donut show quick shares, and sunburst/treemap show hierarchy.",
        "example_title": "Compare LCZ shares in a city",
        "example": [
            "Connect the LCZ map to LCZ map.",
            "Set Chart type to bar (or pie / donut / sunburst / treemap) and tick Use colour-blind palette if needed.",
            "Set paths for Table (CSV) and Figure (PNG), then click Run.",
        ],
        "result": "A CSV table with area (km²) and share (%) for every LCZ class present, plus a chart using the LCZ colours. For geographic rasters, cell area is computed from each row's true latitude; for projected rasters, from the pixel size in the CRS unit.",
        "terms": ["LCZ map", "Colour-blind palette", "CRS"],
        "related": ["lcz_plot_map", "plot_lcz_relationship", "lcz_cal_indices"],
        "links": [
            ("Stewart & Oke (2012), the LCZ scheme", _STEWART),
        ],
    },
    "lcz_plot_parameters": {
        "summary": "Plots maps of the LCZ parameter stack created by Get LCZ parameters, or comparison charts for a spectral-index stack.",
        "when": "Use this after Get LCZ parameters to visualise one parameter, a chosen subset, or all parameters. Map is the default chart. Scatter, radar and correlation charts also need the LCZ map the stack was computed on, and scatter needs two parameter names (for example svf_mean and BSF_mean); the dialog checks this before running. Radar can be restricted to some LCZ classes under Advanced parameters.",
        "example_title": "Map sky view factor for a city",
        "example": [
            "Connect the GeoTIFF produced by Get LCZ parameters to Parameters stack.",
            "In Parameters, select svf_mean (leave empty and tick Plot all parameters to map every band).",
            "Keep Chart type as map and Facet panels on; choose a Figure style and output path.",
            "Click Run.",
        ],
        "result": "One figure per selected parameter (extra files are saved next to the chosen output with _2, _3 … suffixes), or one faceted figure when Facet panels is ticked. Scatter, radar and correlation return a single comparison figure. The default LCZ4py renderer is static Matplotlib, so no browser or extra service is needed.",
        "terms": ["LCZ map", "SVF", "Colour-blind palette"],
        "related": ["lcz_get_parameters", "lcz_get_ucp", "lcz_cal_indices"],
        "links": [
            ("Stewart & Oke (2012), LCZ parameter ranges", _STEWART),
        ],
    },
    "plot_lcz_relationship": {
        "summary": "Compares a continuous raster, such as LST, rainfall or canopy height, across LCZ classes with a box, violin, scatter or heatmap chart.",
        "when": "Use this when you have an LCZ map and a single-band raster on the same area (it can be reprojected automatically). It answers questions such as: are dense-tree LCZs cooler than compact built LCZs?",
        "example_title": "Compare LST between LCZ classes",
        "example": [
            "Connect the LCZ map and a single-band LST raster for one date (export one band if your stack has several dates).",
            "Set Variable name to LST and Units to °C.",
            "Choose Chart type box, a Figure style and an output path, then click Run.",
        ],
        "result": "A chart showing the distribution (box or violin), per-pixel scatter with fit, or aggregated heatmap of the variable for each LCZ class. Scatter adds an OLS fit with R² and p-value; the variable raster is resampled to the LCZ grid before comparison.",
        "terms": ["LCZ map", "LST", "OLS", "Zonal statistics"],
        "related": ["lcz_plot_map", "lcz_cal_area", "lcz_cal_indexes"],
        "links": [
            ("Anjos et al. (2025), LCZ4r / LCZ4py workflow paper", _LCZ4R_PAPER),
        ],
    },
    "plot_grid_only": {
        "summary": "Draws a polygon or point grid layer coloured by a numeric or categorical field, optionally over a web basemap.",
        "when": "Use this for any grid, mesh or boundary layer, inside or outside LCZ analysis: municipal units, gridded climate cells, LCZ polygons, and so on. A web basemap is optional and needs internet access.",
        "example_title": "Map municipal rainfall totals",
        "example": [
            "Connect a polygon layer of municipalities to Grid (polygons).",
            "In Colour by field, choose the rainfall column (numeric columns get a colour bar, text columns a legend).",
            "Set Colormap to Blues, optionally tick Add web basemap, and set Title and the output path.",
            "Click Run.",
        ],
        "result": "A map figure of the layer with a legend or colour bar. If the basemap cannot be loaded, the figure is still produced with a warning; no basemap tiles are embedded in the project.",
        "terms": ["Web basemap", "CRS", "Zonal statistics"],
        "related": ["lcz_cal_indexes", "lcz_plot_interp", "lcz_plot_map"],
        "links": [
            ("contextily documentation (basemaps)", "https://contextily.readthedocs.io/"),
        ],
    },

    # ------------------------------------------- 3. Morphological parameters
    "lcz_get_parameters": {
        "summary": "Assigns 34 morphological and thermal LCZ parameters, such as sky view factor, roughness length and building height, to every pixel using its LCZ class.",
        "when": "Use this after creating an LCZ map when you need the standard LCZ parameter table as rasters or polygons. Values come from the published LCZ lookup table for each class, not from local measurements. Leave Parameters empty to output all 34.",
        "example_title": "Create a parameter stack and per-class polygons",
        "example": [
            "Connect the LCZ map to LCZ map (GeoTIFF, classes 1–17).",
            "In Parameters to keep, select a few names such as svf_mean and z0; leave empty to keep all 34.",
            "Set the output for Parameters stack. Optionally set Parameters (polygons) to also get one polygon per LCZ class.",
            "Click Run.",
        ],
        "result": "A multi-band GeoTIFF with named bands. When you keep all 34 parameters, the stack also includes the LCZ class band (35 bands); when you select a subset, the output contains just the selected parameters. If requested, a polygon layer gives one feature per LCZ class with parameter values as attributes.",
        "terms": ["LCZ map", "SVF", "UCP", "LCZ"],
        "related": ["lcz_plot_parameters", "lcz_get_ucp", "lcz_anthropogenic_heat"],
        "links": [
            ("Stewart & Oke (2012), LCZ parameter ranges", _STEWART),
            ("Anjos et al. (2025), LCZ4r / LCZ4py workflow paper", _LCZ4R_PAPER),
        ],
    },
    "lcz_get_ucp": {
        "summary": "Downloads and aligns Urban Canopy Parameters (UCPs) — building height and fraction, vegetation cover and roughness — to your LCZ map.",
        "when": "Use this when you need urban-form covariates, for example as predictors for Interpolate with machine learning + UCP. You need internet access; raw layers are cached in ~/.lcz4r_cache/ucp. Without stations you get a raster stack; with stations you get a CSV of values at station points instead.",
        "example_title": "Build a UCP raster stack for a city",
        "example": [
            "Connect the LCZ map to LCZ map. Leave Stations (points, optional) empty for a raster stack.",
            "Keep GHSL, WUMPOD, Vegetation and Directional parameters ticked for a complete stack, or untick layers you do not need.",
            "Set the output path for UCP stack and click Run.",
        ],
        "result": "With no stations: a multi-band UCP GeoTIFF aligned to the LCZ map. With a point layer in Stations: a CSV table with UCP values at each station; a raster stack is not produced in that mode. Expect large downloads on the first run.",
        "terms": ["UCP", "GHSL", "WUMPOD", "CHM"],
        "related": ["lcz_plot_parameters", "lcz_interp_map_plus", "lcz_get_parameters"],
        "links": [
            ("GHSL — Global Human Settlement Layer (European Commission JRC)", "https://human-settlement.emergency.copernicus.eu/"),
            ("WUMPOD layers (Zenodo)", "https://zenodo.org/records/10039127"),
        ],
    },

    # ------------------------------------------------------- 4. Remote sensing
    "lcz_get_lst": {
        "summary": "Builds a daily Land Surface Temperature (LST) stack aligned to your LCZ map from GOES, Sentinel-3 or Landsat.",
        "when": "Use this when you need satellite surface temperature for Surface UHI or for comparison with LCZ classes. Choose the source by region and resolution: GOES covers the Americas at roughly 2 km, Sentinel-3 is global at about 1 km, and Landsat is finer but has a longer revisit gap. Use both to let GOES cover the Americas and Sentinel-3 fill the remaining days.",
        "example_title": "Get ten days of summer LST for São Paulo",
        "example": [
            "Connect your LCZ map to LCZ map.",
            "Set Source to sentinel3, Start date to 2024-07-01 and End date to 2024-07-10.",
            "Keep Units as C, choose a path for LST stack and click Run.",
        ],
        "result": "A multi-band GeoTIFF in °C (or K), one band per usable date, named by date. Pixels without a valid scene are NoData. Target hour selects the daytime overpass for GOES and is ignored for Sentinel-3. Cached downloads make repeat runs faster.",
        "terms": ["LST", "GOES", "Sentinel-3", "Landsat", "STAC"],
        "related": ["lcz_uhi_surface", "lcz_plot_map", "plot_lcz_relationship"],
        "links": [
            ("Sentinel-3 SLSTR LST on Planetary Computer", _PC_DATASETS + "sentinel-3-slstr-lst-l2-netcdf"),
            ("Landsat Collection 2 on Planetary Computer", _PC_DATASETS + "landsat-c2-l2"),
            ("Voogt & Oke (2003), thermal remote sensing of urban climates", "https://doi.org/10.1016/S0034-4257(03)00079-8"),
        ],
    },
    "lcz_get_planetary_computer": {
        "summary": "Downloads Sentinel-2, Landsat, land-cover, elevation and other Microsoft Planetary Computer layers, cropped and aligned to your LCZ map.",
        "when": "Use this to obtain the optical bands needed for spectral indices (NDVI, NDBI, NDWI), or static layers such as land cover and elevation. Planetary Computer is free and anonymous. Time-varying collections need a start and end date; static collections ignore dates.",
        "example_title": "Download a cloud-free summer Sentinel-2 stack",
        "example": [
            "Connect your LCZ map to LCZ map.",
            "Set Collection to sentinel-2-l2a, Start date to 2024-06-01 and End date to 2024-08-31.",
            "Keep Max cloud cover (%) at 30 (or lower it to 20 for cleaner scenes).",
            "Set Assets/bands only if you need extra bands, for example B11 for NDBI and MNDWI. Choose the output path and click Run.",
        ],
        "result": "A multi-band GeoTIFF where each band is named after the asset key (for example B04, B03, B02, B08). Default assets are chosen per collection. Use the stack directly in Compute spectral indices.",
        "terms": ["Planetary Computer", "STAC", "Sentinel-2", "Landsat", "Resampling"],
        "related": ["lcz_get_indices", "lcz_plot_parameters", "lcz_get_lst"],
        "links": [
            ("Planetary Computer datasets", _PC_DATASETS),
            ("Sentinel-2 Level-2A on Planetary Computer", _PC_DATASETS + "sentinel-2-l2a"),
            ("STAC specification", "https://stacspec.org/"),
        ],
    },
    "lcz_get_indices": {
        "summary": "Computes spectral indices such as NDVI, NDBI and NDWI from a Planetary Computer imagery stack, keeping the LCZ grid.",
        "when": "Use this after Get Planetary Computer imagery. Each index needs specific bands: NDVI needs red and near-infrared (B04 and B08 for Sentinel-2), while NDBI, MNDWI, NDMI, BSI and BUI also need short-wave infrared (B11 or B12), and LST needs a Landsat thermal band. The default bands of Get Planetary Computer imagery (red, green, blue, near-infrared) allow 28 of the 56 indices; add the SWIR assets there for the rest.",
        "example_title": "Compute vegetation, built-up and water indices",
        "example": [
            "Connect the Sentinel-2 stack from Get Planetary Computer imagery to Imagery stack.",
            "In Indices, leave the selection empty to compute every index the bands allow, or select a few, such as NDVI and NDWI. NDBI needs the B11 asset in the imagery stack.",
            "Set the output path for Indices stack and click Run.",
        ],
        "result": "A multi-band GeoTIFF with one band per requested index, named by index. Pixels outside the LCZ footprint or missing in the source stay NoData. Use the stack in Statistics of spectral indices per LCZ or Plot LCZ morphological parameters.",
        "terms": ["NDVI", "NDBI", "NDWI", "Sentinel-2", "Landsat"],
        "related": ["lcz_get_planetary_computer", "lcz_cal_indices", "plot_lcz_relationship"],
        "links": [
            ("USGS — Landsat spectral indices", "https://www.usgs.gov/landsat-missions/landsat-surface-reflectance-derived-spectral-indices"),
        ],
    },
    "lcz_cal_indices": {
        "summary": "Summarises each spectral index by LCZ class and plots box, bar, scatter, radar, correlation or effect-size charts with a statistics table.",
        "when": "Use this after Compute spectral indices, with the same LCZ map. It shows whether, for example, NDVI or NDBI differs consistently among LCZ classes. Chart type box, bar, both or all gives class summaries; scatter needs X and Y index names (for example NDVI and NDBI) and optionally a third index for marker size under Advanced parameters; radar compares profiles per class; effect_size shows Cohen's d between built (LCZ 1–10) and natural (LCZ 11–17) classes.",
        "example_title": "Compare NDVI across LCZ classes",
        "example": [
            "Connect the LCZ map and the spectral-index stack to LCZ map and Indices stack.",
            "Leave Indices empty to use every band, or list only NDVI, NDBI.",
            "Set Chart type to box (or bar / both / effect_size). For scatter, fill Scatter: X index and Scatter: Y index under Advanced parameters.",
            "Choose a Figure style and Table (CSV) / Figure (PNG) paths, then click Run.",
        ],
        "result": "A long-format CSV table with one row per index and LCZ class (count, mean, median, standard deviation, minimum, maximum, quartiles and 95% confidence limits), plus the chosen chart. Box plots show the full distribution, bars show class means with confidence intervals, effect_size ranks indices by Cohen's d between built and natural classes, and radar compares several indices at once.",
        "terms": ["NDVI", "NDBI", "NDWI", "Confidence interval", "Zonal statistics"],
        "related": ["lcz_get_indices", "plot_lcz_relationship", "lcz_cal_indexes"],
        "links": [
            ("USGS — Landsat spectral indices", "https://www.usgs.gov/landsat-missions/landsat-surface-reflectance-derived-spectral-indices"),
        ],
    },

    # ------------------------------------- 5. Gridded climate / environment
    "lcz_grid_chirps": {
        "summary": "Downloads CHIRPS rainfall (monthly, daily or annual) and resamples it onto your LCZ grid.",
        "when": "Use this for rainfall context, water balance or as input to SPI. CHIRPS is quasi-global at about 5.5 km. Set the time step, years and optional months; leave Months empty for all twelve.",
        "example_title": "Download monthly rainfall for early 2023",
        "example": [
            "Connect your LCZ map to LCZ map.",
            "Set Resolution to monthly, Years to 2023 and Months to 1,2.",
            "Keep Resampling as average, choose the output path for Rainfall stack and click Run.",
        ],
        "result": "A multi-band GeoTIFF in millimetres, one band per month (or day/year), with band names as ISO dates. Use Statistics of a gridded stack per LCZ to summarise it by LCZ class, or Plot LCZ vs. continuous variable after exporting a single band.",
        "terms": ["CHIRPS", "Resampling", "LCZ map"],
        "related": ["lcz_cal_indexes", "plot_lcz_relationship", "lcz_climate_compute_spi"],
        "links": [
            ("CHIRPS rainfall data (UC Santa Barbara)", _CHIRPS),
            ("Funk et al. (2015), CHIRPS dataset paper", "https://doi.org/10.1038/sdata.2015.66"),
        ],
    },
    "lcz_grid_era5": {
        "summary": "Downloads ERA5-Land daily climate variables for Latin America (no account needed) and aligns them to your LCZ grid.",
        "when": "Use this for daily climate variables over Latin America. It needs no credentials. For any other region, or for monthly means worldwide, use ERA5 on the LCZ grid (global, CDS API) instead. Variable codes are t2m (mean 2 m air temperature), t2m_max and t2m_min (daily extremes), td2m (dewpoint), u10 and v10 (wind components), sp (surface pressure) and tp (total precipitation).",
        "example_title": "Get daily temperature and rainfall for Montevideo",
        "example": [
            "Connect an LCZ map inside Latin America to LCZ map.",
            "Set Years to 2023 and Months to 1,2.",
            "In Variables, keep t2m and tp (add others if needed). Keep Resampling as average.",
            "Choose the output path for ERA5 stack and click Run.",
        ],
        "result": "A multi-band GeoTIFF with one band per variable and day, named variable_date. Units are converted to °C, mm and hPa; wind stays in m/s. A study area outside the Latin American mirror stops with a clear message pointing to the global ERA5 tool.",
        "terms": ["ERA5-Land", "Reanalysis", "Resampling"],
        "related": ["lcz_grid_era5_global", "lcz_cal_indexes", "plot_lcz_relationship"],
        "links": [
            ("ERA5-Land daily aggregates for Latin America (Zenodo)", "https://zenodo.org/doi/10.5281/zenodo.10013254"),
            ("Copernicus — ERA5-Land", "https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land"),
        ],
    },
    "lcz_grid_era5_global": {
        "summary": "Downloads global ERA5-Land monthly means through the Copernicus CDS API and aligns them to your LCZ grid.",
        "when": "Use this for any region outside Latin America, or when monthly means are enough. It needs a free Copernicus CDS account and API key. Create a QGIS authentication configuration (Basic authentication, with your CDS key as the password) and select it in CDS credentials. Monthly means offer t2m, td2m, u10, v10, sp and tp, but not daily maximum/minimum temperature.",
        "example_title": "Get global monthly ERA5-Land for Berlin",
        "example": [
            "Create a QGIS authentication configuration containing your CDS API key as the password.",
            "Connect the Berlin LCZ map to LCZ map and set Years to 2023.",
            "Keep Variables as t2m and tp, and select your configuration in CDS credentials.",
            "Choose the output path for ERA5 stack and click Run.",
        ],
        "result": "A multi-band GeoTIFF with one band per variable and month, named variable_date. Temperatures are in °C, precipitation in mm and pressure in hPa. Requests are queued by the CDS service, so the first run can take several minutes.",
        "terms": ["ERA5-Land", "CDS API", "Reanalysis", "Resampling"],
        "related": ["lcz_grid_era5", "lcz_cal_indexes", "plot_lcz_relationship"],
        "links": [
            ("Copernicus CDS — how to get an API key", _CDS_HOWTO),
            ("ERA5-Land monthly means dataset", "https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land-monthly-means"),
        ],
    },
    "lcz_grid_pdsi": {
        "summary": "Downloads the monthly Palmer Drought Severity Index (PDSI) from TerraClimate and resamples it onto your LCZ grid.",
        "when": "Use this to add drought context to an LCZ study. PDSI is precomputed upstream, so no calibration period is needed. Leave Years empty to use the last two complete years.",
        "example_title": "Get monthly PDSI for 2023",
        "example": [
            "Connect your LCZ map to LCZ map.",
            "Set Years to 2023 and leave Months empty for all months.",
            "Keep Resampling as average, choose the output path for PDSI stack and click Run.",
        ],
        "result": "A monthly multi-band GeoTIFF. Negative values mean drier than normal (about −2 to −4 is drought, below −4 extreme drought); positive values mean wet conditions. Use Statistics of a gridded stack per LCZ to compare classes.",
        "terms": ["PDSI", "TerraClimate", "Resampling"],
        "related": ["lcz_cal_indexes", "lcz_climate_compute_spi", "lcz_climate_compute_spei"],
        "links": [
            ("TerraClimate datasets", "https://www.climatologylab.org/terraclimate.html"),
            ("Abatzoglou et al. (2018), TerraClimate paper", "https://doi.org/10.1038/sdata.2017.191"),
        ],
    },
    "lcz_grid_pollution_ghap": {
        "summary": "Downloads GHAP air-pollution layers (PM2.5, O3, CO) and aligns them to your LCZ grid.",
        "when": "Use this for air-quality context without credentials. Choose Pollutants, Resolution and optional years/months. Note that O3 and CO are available only as annual data; PM2.5 also has monthly and daily products.",
        "example_title": "Get monthly PM2.5 for a summer",
        "example": [
            "Connect your LCZ map to LCZ map.",
            "Set Pollutants to pm25, Resolution to monthly, Years to 2020 and Months to 6,7,8.",
            "Choose the output path for Pollution stack and click Run.",
        ],
        "result": "A multi-band GeoTIFF with one band per pollutant and period, named pollutant_date. Use Statistics of a gridded stack per LCZ to see how pollution differs by LCZ class, or Plot LCZ vs. continuous variable for one band.",
        "terms": ["GHAP", "PM2.5", "LCZ map"],
        "related": ["lcz_grid_pollution_merra2", "lcz_cal_indexes", "plot_lcz_relationship"],
        "links": [
            ("GHAP dataset (Zenodo)", "https://doi.org/10.5281/zenodo.10800980"),
            ("Anjos et al. (2025), LCZ4r / LCZ4py workflow paper", _LCZ4R_PAPER),
        ],
    },
    "lcz_grid_pollution_merra2": {
        "summary": "Downloads NASA MERRA-2 aerosol layers (PM2.5, AOD, SO2) and aligns them to your LCZ grid.",
        "when": "Use this when you need MERRA-2 aerosols or AOD. It requires a free NASA Earthdata Login. In QGIS, create a Basic authentication configuration with your Earthdata username and password, then select it in Earthdata credentials. SO2 is monthly only.",
        "example_title": "Get monthly PM2.5 and AOD for 2023",
        "example": [
            "Create a QGIS authentication configuration with your Earthdata username and password.",
            "Connect your LCZ map, set Pollutants to pm25 and aod, Resolution to monthly and Years to 2023.",
            "Select your configuration in Earthdata credentials, choose the output path for Pollution stack and click Run.",
        ],
        "result": "A multi-band GeoTIFF with one band per pollutant and period, named pollutant_date. PM2.5 is derived from MERRA-2 aerosol species and expressed in µg/m³; AOD is unitless.",
        "terms": ["MERRA-2", "AOD", "PM2.5", "Earthdata Login"],
        "related": ["lcz_grid_pollution_ghap", "lcz_cal_indexes", "plot_lcz_relationship"],
        "links": [
            ("NASA MERRA-2 project", "https://gmao.gsfc.nasa.gov/reanalysis/MERRA-2/"),
            ("NASA Earthdata Login", _EARTHDATA),
        ],
    },
    "lcz_cal_indexes": {
        "summary": "Summarises any band of an LCZ-aligned gridded stack (rainfall, ERA5, PDSI, pollution or LST) by LCZ class.",
        "when": "Use this after any gridded download tool to compute zonal statistics for each LCZ class. The stack must be the GeoTIFF produced by that tool, on the same grid as the LCZ map. Leave Band empty to pool all bands, or give a band name or its 1-based number.",
        "example_title": "Summarise monthly CHIRPS rainfall by LCZ",
        "example": [
            "Connect your LCZ map and the CHIRPS GeoTIFF to Gridded stack.",
            "Leave Band empty to pool all months, or enter 1 for the first month.",
            "Set Variable label to Rainfall and Units to mm.",
            "Choose output paths for Table (CSV) and Figure (PNG), then click Run.",
        ],
        "result": "A table with one row per LCZ class (pixel count, mean, standard deviation, minimum, maximum, median) and a chart of class means. Use Band to avoid mixing dates or variables in the same summary.",
        "terms": ["Zonal statistics", "CHIRPS", "ERA5-Land", "PDSI", "Resampling"],
        "related": ["lcz_cal_indices", "plot_lcz_relationship", "lcz_grid_chirps"],
        "links": [
            ("CHIRPS rainfall data (UC Santa Barbara)", _CHIRPS),
            ("Anjos et al. (2025), LCZ4r / LCZ4py workflow paper", _LCZ4R_PAPER),
        ],
    },

    # ------------------------------------------- 6. Time series / anomalies
    "lcz_ts": {
        "summary": "Plots a time series of station observations, such as air temperature, averaged and compared by LCZ class.",
        "when": "Use this with an LCZ map and station observations. Each station is assigned to the LCZ class at its location. Choose an averaging frequency (hour to year) and optionally split the chart by season, month or time of day.",
        "example_title": "Hourly air temperature by LCZ in Berlin",
        "example": [
            "Connect the LCZ map to LCZ map and the Berlin stations point layer to Station observations.",
            "Choose the Date/time field, Variable field, and Station id field.",
            "Set Time frequency to hour and Chart type to basic_line. Optionally set Split by to month.",
            "Set output paths for Figure (PNG) and the optional Table (CSV), then click Run.",
        ],
        "result": "One curve per LCZ class (or a heatmap) of the averaged variable, plus an optional table. Stations outside valid LCZ classes 1–17 are excluded. Use the advanced year, month and date filters to narrow the period.",
        "terms": ["Station data", "LCZ", "Air temperature"],
        "related": ["lcz_anomaly", "lcz_uhi_intensity", "lcz_dtr"],
        "links": [
            ("Example station dataset — Berlin (CSV)", _EXAMPLE_DATA),
        ],
    },
    "lcz_anomaly": {
        "summary": "Shows how much each station, and its LCZ class, is warmer or cooler than the network average.",
        "when": "Use this to compare stations or LCZ classes against the mean of all stations for the chosen period. Positive anomalies are warmer than the network mean, negative anomalies are cooler.",
        "example_title": "Which LCZ classes are warmest in Berlin?",
        "example": [
            "Connect the LCZ map and the Berlin stations layer, and choose the Date/time, Variable and Station id fields.",
            "Keep Chart type as diverging_bar (or choose bar, dot, lollipop or scatter).",
            "Leave Split by empty for one chart, or choose season or month for faceted charts.",
            "Set the figure and optional table paths, then click Run.",
        ],
        "result": "A chart ordered by anomaly, with warm anomalies on one side of zero and cool anomalies on the other, plus an optional table with station, LCZ, mean value, reference value, anomaly and sample count. The reference is the network mean for each time step.",
        "terms": ["Anomaly", "Station data", "Air temperature"],
        "related": ["lcz_ts", "lcz_anomaly_map", "lcz_uhi_intensity"],
        "links": [
            ("Example station dataset — Berlin (CSV)", _EXAMPLE_DATA),
        ],
    },
    "lcz_anomaly_map": {
        "summary": "Interpolates station anomalies relative to the network mean into a raster aligned to the LCZ map.",
        "when": "Use this to turn station anomalies into a continuous map. You need at least two stations sharing each time step. Kriging is the default; LCZ as drift (external drift kriging) uses the LCZ class pattern as a trend when at least two LCZ classes are present.",
        "example_title": "Map temperature anomalies across Berlin",
        "example": [
            "Connect the LCZ map and Berlin stations, and choose the Date/time, Variable and Station id fields.",
            "Set Spatial resolution (m) to 100 and Temporal resolution to hour (or day).",
            "Keep Method as krige, Variogram model as Sph and Use LCZ as drift ticked.",
            "Choose the output path for Anomaly raster and click Run.",
        ],
        "result": "A multi-band GeoTIFF with one band per time step (or one band per group when Split by is set). Each band is the interpolated anomaly: station value minus the network mean for that time step.",
        "terms": ["Anomaly", "Kriging", "External Drift Kriging", "Variogram", "Station data"],
        "related": ["lcz_anomaly", "lcz_plot_interp", "lcz_variogram"],
        "links": [
            ("Example station dataset — Berlin (CSV)", _EXAMPLE_DATA),
        ],
    },

    # ------------------------------------------------------ 7. Urban heat island
    "lcz_uhi_intensity": {
        "summary": "Calculates air Urban Heat Island (UHI) intensity from station data: mean urban temperature minus mean rural temperature.",
        "when": "Use this with station air temperature and an LCZ map. With Method LCZ, built classes 1–10 are urban and natural classes 11–16 are rural (water, class 17, is excluded). With Method manual, list urban and rural station IDs yourself.",
        "example_title": "Hourly air UHI intensity in Berlin",
        "example": [
            "Connect the LCZ map and Berlin stations, and choose the Date/time, Variable and Station id fields.",
            "Set Time frequency to hour, Urban/rural definition to LCZ (built LCZ 1–10 = urban, natural LCZ 11–16 = rural), and Split by to month if you want one panel per month.",
            "Optionally tick Group urban/rural in one panel to show urban, rural and UHI together.",
            "Set the figure and optional table paths, then click Run.",
        ],
        "result": "A UHI time series (urban minus rural, in °C) with an optional table of urban mean, rural mean and UHI. Time steps where either the urban or rural side has no valid observation are dropped, so a missing rural reference never becomes a false zero. For satellite surface temperature, use Surface UHI (LST-based) instead.",
        "terms": ["UHI", "Air temperature", "Station data", "LCZ"],
        "related": ["lcz_uhi_surface", "lcz_anomaly", "lcz_ts"],
        "links": [
            ("Example station dataset — Berlin (CSV)", _EXAMPLE_DATA),
            ("Anjos et al. (2025), LCZ4r / LCZ4py workflow paper", _LCZ4R_PAPER),
        ],
    },
    "lcz_uhi_surface": {
        "summary": "Calculates Surface Urban Heat Island (SUHI) metrics from an LST stack and LCZ map, from simple urban–rural differences to hotspots and persistence.",
        "when": "Use this after Get land surface temperature. Choose one method per run for a single clear result. Urban_rural compares urban and rural mean LST; percentile uses a low rural percentile as baseline; lcz compares each class with the reference LCZ; utfvi maps thermal comfort classes; hotspot finds significant hot/cold clusters; transect builds an urban–rural gradient; persistence maps how often each pixel is hotter than the rural baseline.",
        "example_title": "Compare each LCZ class with low plants",
        "example": [
            "Connect the LCZ map and the LST stack (same grid) to LCZ map and LST stack.",
            "Set Method to lcz and keep Reference LCZ at 14 (low plants), or change it to match your rural class.",
            "Choose a Figure style and output paths for Table (CSV) and Figure (PNG). For spatial methods you can also set SUHI raster.",
            "Click Run.",
        ],
        "result": "A figure and table for the chosen method (for example mean ΔT per LCZ against the reference class), and a raster for spatial methods such as percentile, hotspot, transect or persistence. SUHI measures surface temperature, not air temperature; interpret it alongside, not instead of, station-based UHI.",
        "terms": ["SUHI", "LST", "UTFVI", "Hotspot (Getis-Ord Gi*)", "Reference LCZ"],
        "related": ["lcz_get_lst", "lcz_plot_map", "lcz_uhi_intensity"],
        "links": [
            ("Voogt & Oke (2003), thermal remote sensing of urban climates", "https://doi.org/10.1016/S0034-4257(03)00079-8"),
            ("Anjos et al. (2025), LCZ4r / LCZ4py workflow paper", _LCZ4R_PAPER),
        ],
    },

    # ------------------------------------- 8. Interpolation / geostatistics
    "lcz_interp_map": {
        "summary": "Interpolates station air temperature or another variable onto a regular grid aligned to the LCZ map using kriging, RBF or IDW.",
        "when": "Use this when you need a continuous surface from station observations. Kriging with LCZ as drift is the LCZ-informed default. RBF and IDW are faster alternatives that ignore LCZ. Check quality first with Evaluate interpolation.",
        "example_title": "Kriging interpolation of Berlin air temperature",
        "example": [
            "Connect the LCZ map and Berlin stations, and choose the Date/time, Variable and Station id fields.",
            "Set Spatial resolution (m) to 100 and Temporal resolution to hour.",
            "Keep Method as krige, Variogram model as Sph and Use LCZ as drift ticked.",
            "Choose the output path for Interpolated raster and click Run.",
        ],
        "result": "A multi-band GeoTIFF aligned to the LCZ grid, one band per time step (or per group when Split by is set). For kriging with drift, at least two distinct LCZ classes must be present among the stations; otherwise ordinary kriging is used.",
        "terms": ["Kriging", "External Drift Kriging", "RBF", "IDW", "Station data"],
        "related": ["lcz_interp_eval", "lcz_variogram", "lcz_plot_interp"],
        "links": [
            ("Example station dataset — Berlin (CSV)", _EXAMPLE_DATA),
            ("Anjos et al. (2025), LCZ4r / LCZ4py workflow paper", _LCZ4R_PAPER),
        ],
    },
    "lcz_interp_map_plus": {
        "summary": "Predicts a temperature surface from station data and Urban Canopy Parameters using Random Forest or linear regression (OLS), which suits areas with few stations.",
        "when": "Use this when station density is low and LCZ/UCP predictors can supply spatial detail. Choose Random Forest for non-linear relationships, or OLS for a fast, interpretable linear model. The first run downloads UCP layers and may take time.",
        "example_title": "Random Forest interpolation with UCP for Berlin",
        "example": [
            "Connect the LCZ map and Berlin stations, and choose the Date/time, Variable and Station id fields.",
            "Keep Model as rf, Spatial resolution (m) at 100 and Temporal resolution at hour.",
            "Set Trees (rf) to 200; leave PCA and Add LCZ parameters as predictors off unless you need them.",
            "Set the output for Interpolated raster and optionally Uncertainty raster and Feature importance (CSV), then click Run.",
        ],
        "result": "A predicted GeoTIFF on the LCZ grid, an optional uncertainty raster (the spread of Random Forest tree predictions) and an optional CSV ranking predictor importance. The model is validated separately with Evaluate ML interpolation.",
        "terms": ["Random Forest", "OLS", "UCP", "PCA", "Station data"],
        "related": ["lcz_interp_eval_plus", "lcz_get_ucp", "lcz_plot_interp"],
        "links": [
            ("Example station dataset — Berlin (CSV)", _EXAMPLE_DATA),
            ("scikit-learn — Random Forest user guide", "https://scikit-learn.org/stable/modules/ensemble.html#forest"),
        ],
    },
    "lcz_interp_eval": {
        "summary": "Estimates how accurately kriging, RBF or IDW interpolation predicts station values, using leave-one-out or hold-out cross-validation.",
        "when": "Use this before trusting an interpolated map, or to compare methods. Leave One-out cross-validation is on by default; untick it to use a random hold-out split controlled by Train ratio.",
        "example_title": "Validate kriging against Berlin stations",
        "example": [
            "Connect the LCZ map and Berlin stations, and choose the Date/time, Variable and Station id fields.",
            "Keep Leave-one-out cross-validation ticked, Temporal resolution as hour, and Variogram model as Sph.",
            "Keep Use LCZ as drift ticked and set the output path for Table (CSV).",
            "Click Run.",
        ],
        "result": "A CSV table with one row per station and time step: observed, predicted, residual, RMSE and MAE. Summarise RMSE and MAE by time or station to see where the interpolation struggles; lower values mean better accuracy in the variable's units.",
        "terms": ["LOOCV", "RMSE", "MAE", "Kriging", "Station data"],
        "related": ["lcz_interp_map", "lcz_interp_eval_plus", "lcz_variogram"],
        "links": [
            ("Example station dataset — Berlin (CSV)", _EXAMPLE_DATA),
        ],
    },
    "lcz_interp_eval_plus": {
        "summary": "Cross-validates the machine-learning interpolation (Random Forest or OLS with UCP) and reports per-station accuracy.",
        "when": "Use this to check whether the extra predictors in Interpolate with machine learning + UCP actually improve predictions. Keep Leave One-out cross-validation ticked, or untick it for a hold-out split.",
        "example_title": "Validate Random Forest interpolation for Berlin",
        "example": [
            "Connect the LCZ map and Berlin stations, and choose the Date/time, Variable and Station id fields.",
            "Keep Model as rf, Leave-one-out cross-validation ticked and Trees (rf) at 200.",
            "Set Temporal resolution to hour and choose the output path for Table (CSV).",
            "Click Run.",
        ],
        "result": "A CSV table with observed, predicted, residual, RMSE, MAE and R² for each station and group. Compare it with the kriging evaluation on the same period; the model with lower RMSE and higher R² is not automatically better everywhere, so also inspect residuals spatially.",
        "terms": ["Random Forest", "OLS", "LOOCV", "RMSE", "MAE"],
        "related": ["lcz_interp_map_plus", "lcz_interp_eval", "lcz_get_ucp"],
        "links": [
            ("Example station dataset — Berlin (CSV)", _EXAMPLE_DATA),
        ],
    },
    "lcz_variogram": {
        "summary": "Computes an empirical semivariogram of station data and fits a theoretical model that describes how similarity decays with distance.",
        "when": "Use this before kriging to understand spatial correlation and choose a variogram model. It uses station coordinates, so a spatial resolution value is not needed for the calculation. Choose Sph, Exp, Gau or Ste.",
        "example_title": "Explore spatial correlation of Berlin temperature",
        "example": [
            "Connect the LCZ map and Berlin stations, and choose the Date/time, Variable and Station id fields.",
            "Keep Model as Sph and Lags at 20; leave Max distance at 0 to use the 90th percentile of station distances.",
            "Set the output paths for Table (CSV) and Figure (PNG), then click Run.",
        ],
        "result": "A CSV table of empirical semivariance by distance lag and a figure with the fitted model. A short range means nearby stations are similar only over short distances; a long range supports interpolating across a wider gap.",
        "terms": ["Variogram", "Kriging", "Station data"],
        "related": ["lcz_interp_map", "lcz_interp_eval", "lcz_plot_interp"],
        "links": [
            ("Example station dataset — Berlin (CSV)", _EXAMPLE_DATA),
        ],
    },
    "lcz_plot_interp": {
        "summary": "Creates a cartographic figure of an interpolated raster, with units, a colour palette, legend, scale bar and north arrow.",
        "when": "Use this after Interpolate air temperature or Interpolate with machine learning + UCP to turn the GeoTIFF into a clean map for a report. Choose a colour-vision-deficiency-safe palette that matches the variable.",
        "example_title": "Map interpolated air temperature",
        "example": [
            "Connect the interpolated GeoTIFF to Interpolated raster.",
            "Set Palette to muted (good for temperature), enter Units such as °C, and set Title and caption if needed.",
            "Tick Facet bands to show every time step as a small multiple, or leave it off to map the selected band.",
            "Choose the output path for Figure (PNG) and click Run.",
        ],
        "result": "A map figure with a legend or colour bar, scale bar and north arrow. Scale bar and north arrow are skipped for geographic CRS or if no georeferencing is available; the map itself is still drawn.",
        "terms": ["Colour-blind palette", "CRS", "Kriging"],
        "related": ["lcz_interp_map", "lcz_interp_map_plus", "lcz_plot_map"],
        "links": [
            ("Example station dataset — Berlin (CSV)", _EXAMPLE_DATA),
        ],
    },

    # ------------------------------------ 9. Climate metrics and comfort
    "lcz_dtr": {
        "summary": "Computes the Diurnal Temperature Range (DTR = daily maximum minus daily minimum) at each station and compares it across LCZ classes.",
        "when": "Use this with sub-daily air temperature (for example hourly) so that each day has a maximum and a minimum. With fewer observations per day, DTR may be underestimated. Leave Split by empty for one distribution, or use season or month.",
        "example_title": "Daily DTR by LCZ in Berlin",
        "example": [
            "Connect the LCZ map and Berlin stations, and choose the Date/time, Variable and Station id fields.",
            "Keep Temporal resolution as day and Split by empty (or set season).",
            "Choose a Figure style and output paths for Table (CSV) and Figure (PNG), then click Run.",
        ],
        "result": "A CSV table with one row per station per day and a box plot of DTR values grouped by LCZ class. Built LCZ 1–10 and natural LCZ 11–17 are distinguished in the chart. Higher DTR means a larger day–night swing.",
        "terms": ["DTR", "Station data", "Air temperature", "LCZ"],
        "related": ["lcz_ts", "lcz_degree_hours", "lcz_uhi_intensity"],
        "links": [
            ("Example station dataset — Berlin (CSV)", _EXAMPLE_DATA),
        ],
    },
    "lcz_degree_hours": {
        "summary": "Accumulates cooling or heating degree-hours per station and LCZ class relative to a comfort base temperature (default 18 °C).",
        "when": "Use this to measure heat exposure (cooling) or cold exposure (heating) in different LCZ classes. The calculation assumes hourly observations; with a different interval each row counts as one step, so check the sample count column. Set Base temperature and Type (cooling or heating).",
        "example_title": "Cooling degree-hours by LCZ in Berlin",
        "example": [
            "Connect the LCZ map and Berlin stations, and choose the Date/time, Variable and Station id fields.",
            "Keep Base temperature at 18 and Type as cooling (choose heating for HDH).",
            "Optionally set Split by to season and choose output paths for Table (CSV), optional Totals (CSV) and Figure (PNG).",
            "Click Run.",
        ],
        "result": "A table per station and period, optional total degree-hours, and a figure comparing LCZ classes. Cooling degree-hours rise when T is above the base; heating degree-hours rise when T is below it.",
        "terms": ["Degree hours", "Station data", "Air temperature"],
        "related": ["lcz_dtr", "lcz_utci", "lcz_ts"],
        "links": [
            ("Example station dataset — Berlin (CSV)", _EXAMPLE_DATA),
        ],
    },
    "lcz_utci": {
        "summary": "Calculates the Universal Thermal Climate Index (UTCI) from air temperature, wind speed, relative humidity and mean radiant temperature.",
        "when": "Use this to compare outdoor thermal comfort between LCZ classes. Each required input can be a raster or a constant value. Wind speed is at 10 m in m/s and relative humidity in %. If Mean radiant temperature is left empty, it is estimated from the LCZ sky view factor when an LCZ map is supplied, otherwise it is assumed equal to air temperature. This is a simplified screening approximation, not a certified UTCI assessment.",
        "example_title": "Thermal comfort map for a summer afternoon",
        "example": [
            "Connect an air-temperature raster to Air temperature (C) and a wind raster to Wind speed (m/s); enter constants for Relative humidity (%), for example 60.",
            "Leave Mean radiant temperature empty and optionally connect the LCZ map; it helps estimate radiant temperature from sky view factor.",
            "Set Output to index for a continuous UTCI map, or category for stress classes. Choose a Figure style and output paths.",
            "Click Run.",
        ],
        "result": "A UTCI raster (only when at least one raster input is supplied) and a figure. Values are equivalent temperatures in °C; categories run from cold stress through no thermal stress to heat stress. Use it to compare scenarios or LCZ classes, not as a substitute for a full UTCI operational calculation.",
        "terms": ["UTCI", "SVF", "Mean radiant temperature", "Air temperature"],
        "related": ["lcz_degree_hours", "lcz_anthropogenic_heat", "lcz_uhi_intensity"],
        "links": [
            ("UTCI — Universal Thermal Climate Index", "https://www.utci.org/"),
            ("Anjos et al. (2025), LCZ4r / LCZ4py workflow paper", _LCZ4R_PAPER),
        ],
    },
    "lcz_anthropogenic_heat": {
        "summary": "Estimates anthropogenic heat flux (QF, W/m²) per pixel from LCZ classes, using class-based literature values or an energy-balance estimate.",
        "when": "Use this to map human heat emissions from an LCZ map without energy-consumption data. The simple method uses literature-derived ranges per LCZ class (their midpoints). The detailed method combines LCZ morphology — building surface fraction (BSF), impervious surface fraction (ISF) and height of roughness elements (HRE) — in an energy-balance estimate.",
        "example_title": "Estimate anthropogenic heat for Berlin",
        "example": [
            "Connect your LCZ map to LCZ map.",
            "Set Method to simple (or detailed for the morphology-based estimate).",
            "Choose a Figure style and output paths for Heat flux raster and Figure (PNG).",
            "Click Run.",
        ],
        "result": "A GeoTIFF of QF in W/m² aligned to the LCZ map, plus a figure. NoData pixels (class 0) receive QF = 0 and are excluded from statistics. These are class-based estimates, not metered emissions.",
        "terms": ["Anthropogenic heat flux", "LCZ map", "BSF", "ISF", "HRE"],
        "related": ["lcz_get_parameters", "lcz_utci", "plot_lcz_relationship"],
        "links": [
            ("Anjos et al. (2025), LCZ4r / LCZ4py workflow paper", _LCZ4R_PAPER),
            ("Stewart & Oke (2012), LCZ classes", _STEWART),
        ],
    },

    # ------------------------------------------------------------ 10. Drought
    "lcz_climate_compute_spi": {
        "summary": "Computes the Standardised Precipitation Index (SPI) at one or more accumulation scales from a monthly rainfall table.",
        "when": "Use this after you have a monthly rainfall table with a date column, a rainfall column and, ideally, a location/group column (for example one code per city or station). Common scales are 1, 3, 6 and 12 months. Set a reference period if your record is long enough; WMO recommends at least 30 years for a stable fit.",
        "example_title": "Compute SPI for a monthly rainfall record",
        "example": [
            "Prepare a table with monthly date, rainfall in mm and a location code; connect it to Monthly observations table.",
            "Choose the Date field, Rainfall field (mm) and Group/location field. Leave the group field empty only if the table describes a single place.",
            "Keep Scales at 1,3,6,12 and optionally fill Reference start and Reference end (for example 1991-01-01 to 2020-12-31).",
            "Set the output path for SPI table (CSV) and click Run.",
        ],
        "result": "A CSV table with the original columns plus one SPI column per scale. Negative values mean drier than the reference, positive values wetter: about −1 is moderately dry, −1.5 severely dry and −2 or below extremely dry. Keep the same reference period when comparing places or periods.",
        "terms": ["SPI", "Reference period", "CHIRPS"],
        "related": ["lcz_climate_compute_spei", "lcz_grid_pdsi", "lcz_grid_chirps"],
        "links": [
            ("WMO — Standardized Precipitation Index user guide", "https://www.droughtmanagement.info/literature/WMO_standardized_precipitation_index_user_guide_en_2012.pdf"),
        ],
    },
    "lcz_climate_compute_spei": {
        "summary": "Computes the Standardised Precipitation–Evapotranspiration Index (SPEI) from monthly rainfall and potential evapotranspiration (PET).",
        "when": "Use SPEI instead of SPI when temperature and water demand matter. With PET method column, provide a monthly PET column in mm. With Thornthwaite, provide a monthly mean temperature column in °C and LCZ4py derives PET. A location/group column is recommended when the table has several places.",
        "example_title": "Compute SPEI from rainfall and temperature",
        "example": [
            "Prepare a monthly table with date, rainfall (mm), mean temperature (°C) and a location code; connect it to Monthly observations table.",
            "Choose the Date field, Rainfall field (mm) and Group/location field.",
            "Set PET method to thornthwaite and choose Temperature field (C). For the column method, choose PET field (mm) instead.",
            "Keep Scales at 1,3,6,12, optionally set the reference period, choose the output path for SPEI table (CSV) and click Run.",
        ],
        "result": "A CSV table with the original columns plus one SPEI column per scale. Negative values indicate water deficit relative to the reference, positive values water surplus. SPEI responds to both rainfall and evaporative demand, so it can differ from SPI in warming climates.",
        "terms": ["SPEI", "SPI", "PET", "Reference period"],
        "related": ["lcz_climate_compute_spi", "lcz_grid_pdsi", "lcz_grid_chirps"],
        "links": [
            ("Vicente-Serrano et al. (2010), SPEI paper", "https://doi.org/10.1175/2009JCLI2909.1"),
            ("WMO — Standardized Precipitation Index user guide", "https://www.droughtmanagement.info/literature/WMO_standardized_precipitation_index_user_guide_en_2012.pdf"),
        ],
    },
}


# --------------------------------------------------------------------------
# Lookup helpers (shared by Processing help, Markdown generator and tests)
# --------------------------------------------------------------------------
def notebook_url(stem, lang="en"):
    """Colab URL for the English or Portuguese tutorial notebook."""
    return "%snotebooks/%s.%s.ipynb" % (_COLAB, stem, lang)


def links_for(func):
    """Source code, both tutorial notebooks and the extra authoritative links."""
    out = []
    if func in SOURCES:
        out.append(("Source code (LCZ4py)", _BLOB + "LCZ4py/" + SOURCES[func]))
    stem = TUTORIALS.get(func)
    if stem:
        out.append(("Tutorial notebook (English, Colab)", notebook_url(stem, "en")))
        out.append(("Tutorial notebook (português, Colab)", notebook_url(stem, "pt")))
    out.extend(DOCS.get(func, {}).get("links", ()))
    return out


def terms_for(func):
    """List of (term, definition) pairs selected for this tool."""
    return [(key, GLOSSARY[key]) for key in DOCS.get(func, {}).get("terms", ()) if key in GLOSSARY]


# --------------------------------------------------------------------------
# Markdown guide generator (used by tools/build_docs.py)
# --------------------------------------------------------------------------
LEARNING_PATHS = (
    ("Create and describe an LCZ map",
     ("lcz_get_map", "lcz_plot_map", "lcz_cal_area", "lcz_get_parameters", "lcz_plot_parameters")),
    ("Satellite land surface heat",
     ("lcz_get_lst", "lcz_uhi_surface", "plot_lcz_relationship")),
    ("Station air temperature and urban heat island",
     ("lcz_ts", "lcz_uhi_intensity", "lcz_anomaly", "lcz_anomaly_map", "lcz_dtr")),
    ("Spatial interpolation of station data",
     ("lcz_variogram", "lcz_interp_map", "lcz_interp_eval", "lcz_interp_map_plus",
      "lcz_interp_eval_plus", "lcz_plot_interp")),
    ("Rainfall, drought and climate indices",
     ("lcz_grid_chirps", "lcz_climate_compute_spi", "lcz_climate_compute_spei",
      "lcz_grid_pdsi", "lcz_cal_indexes")),
)

_OUTPUT_KINDS = {
    "raster": "raster, GeoTIFF",
    "vector": "vector, GeoPackage",
    "figure": "figure, PNG",
    "table": "table, CSV",
}


def _term_body(definition):
    """Strip the leading 'Term — ' so tables and bullets do not repeat the label."""
    for sep in (" — ", " - "):
        if sep in definition:
            return definition.split(sep, 1)[1]
    return definition


def _md_link(label, url):
    if "(" in url or ")" in url or " " in url:
        return "[%s](<%s>)" % (label, url)
    return "[%s](%s)" % (label, url)


def _outputs_line(spec):
    outputs = spec.get("outputs") or []
    if not outputs:
        return "No output dataset. This tool deletes cached files."
    parts = []
    for out in outputs:
        kind = _OUTPUT_KINDS.get(out.get("kind"), out.get("kind", "output"))
        optional = " (optional)" if out.get("optional") else ""
        parts.append("`%s` — %s%s" % (out["label"], kind, optional))
    return "; ".join(parts) + "."


def _cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def _key_md(row):
    out = "`%s`" % row["key"]
    kw = row.get("kw")
    if kw and kw != row["key"].lower():
        out += " → `%s`" % kw
    return out


def _parameters_md(spec):
    lines = [
        "**Input parameters.**", "",
        "| Parameter | Key | Type | Required | Advanced | Default / choices |",
        "|---|---|---|---|---|---|",
    ]
    for r in specdocs.param_rows(spec):
        lines.append("| %s | %s | %s | %s | %s | %s |" % (
            _cell(r["label"]), _key_md(r), _cell(specdocs.type_label(r, "en")),
            _cell(specdocs.requirement_text(r, "en")), "yes" if r["advanced"] else "no",
            _cell(specdocs.detail_text(r, "en"))))
    lines.append("")
    return lines


def _generated_md(spec):
    rows = specdocs.output_rows(spec)
    lines = ["**Generated outputs.**", ""]
    if not rows:
        return lines + ["No output files. The tool returns only a confirmation message.", ""]
    lines += ["| Output | Key | Format | Notes |", "|---|---|---|---|"]
    for r in rows:
        notes = []
        if r["optional"]:
            notes.append("optional")
        if r["implicit"]:
            notes.append("optional HTML report with embedded figures and tables")
        if r["colormap"]:
            notes.append("LCZ colour table included")
        if r["has_bands"]:
            notes.append("band names written in the GeoTIFF")
        lines.append("| %s | `%s` | %s | %s |" % (
            _cell(r["label"]), r["key"], r["format"], _cell("; ".join(notes) or "—")))
    lines.append("")
    return lines


def render_markdown(specs):
    """Build the complete Markdown guide from DOCS + the declarative SPECS."""
    title_by_func = {s["func"]: s["title"] for s in specs}
    groups = []
    for spec in specs:
        if spec["group"] not in groups:
            groups.append(spec["group"])

    def related_links(func):
        names = []
        for other in DOCS.get(func, {}).get("related", ()):
            if other in title_by_func:
                names.append("[%s](#%s)" % (title_by_func[other], other))
        return ", ".join(names) if names else "—"

    lines = [
        "# LCZ4QGIS — Function guide",
        "",
        "LCZ4QGIS brings the [LCZ4py](%s) library into QGIS as Processing algorithms. "
        "Each algorithm downloads, computes, plots or summarises Local Climate Zone (LCZ) data; "
        "the heavy work runs in a separate Python environment so it never conflicts with QGIS's own Python."
        % LCZ4PY_REPO,
        "",
        "> This guide is generated from `lcz4qgis/docs.py`. The same text — summary, example, key terms and "
        "links — appears in the **Help** panel of every algorithm in the QGIS Processing Toolbox.",
        "",
        "## How to read a tool page",
        "",
        "Every tool below follows the same structure:",
        "",
        "- **Summary** — what the tool does in one sentence.",
        "- **When to use it** — the decision it helps with and what it needs.",
        "- **Input parameters** — every widget shown by QGIS, including advanced options, with key, type, defaults and choices.",
        "- **Generated outputs** — every file or report produced, its format and any implicit HTML report.",
        "- **Example** — a short step-by-step QGIS workflow you can copy.",
        "- **What you get** — outputs and how to read them.",
        "- **Key terms** — the technical words used on that page, explained simply.",
        "- **Related tools** — the natural next step in the workflow.",
        "- **Sources and tutorials** — LCZ4py source code, English and Portuguese Colab notebooks, and authoritative references.",
        "",
        "Figure and table tools can also write a styled **HTML report** when the `Report (HTML)` output is set.",
        "",
        "## Before you start",
        "",
        "1. **Set up the LCZ4py environment.** Open *Settings › Options › LCZ4QGIS* and install the managed "
        "environment, or point to an existing Python 3.10+ interpreter that can import LCZ4py. "
        "The LCZ4QGIS `README.md` has the development setup.",
        "2. **Get an LCZ map.** Use one of the tools in *1 - LCZ maps* if you do not already have a GeoTIFF "
        "with LCZ classes 1–17 (0 = no data).",
        "3. **Prepare station data when needed.** Tools that start from `Station observations` expect a point "
        "layer or table with a date/time column, the measured value column, a station ID column and point "
        "geometry (or latitude/longitude fields in the advanced section).",
        "4. **Keep outputs in a project folder.** Cache files in `~/.lcz4r_cache` speed up repeat runs but are "
        "not a substitute for saved results.",
        "",
        "## Learning paths",
        "",
        "If you are new to LCZ analysis, follow one of these short sequences instead of reading all 41 tools first:",
        "",
    ]
    for i, (name, funcs) in enumerate(LEARNING_PATHS, 1):
        links = " → ".join(
            "[%s](#%s)" % (title_by_func[f], f) for f in funcs if f in title_by_func)
        lines.append("%d. **%s:** %s" % (i, name, links))
    lines += [
        "",
        "## Technical terms",
        "",
        "Terms are listed in alphabetical order and reused consistently in the tool pages.",
        "",
        "| Term | Meaning |",
        "|---|---|",
    ]
    for term in sorted(GLOSSARY, key=lambda k: k.lower()):
        body = _term_body(GLOSSARY[term]).replace("|", "\\|")
        lines.append("| **%s** | %s |" % (term, body))
    lines += ["", "## Tools by group", ""]

    for group in groups:
        count = sum(1 for s in specs if s["group"] == group)
        lines += ["### %s (%d tools)" % (group, count), ""]
        for spec in (s for s in specs if s["group"] == group):
            func = spec["func"]
            doc = DOCS.get(func, {})
            summary = doc.get("summary", spec.get("help", ""))
            lines += [
                "<a id=\"%s\"></a>" % func,
                "",
                "#### %s" % spec["title"],
                "",
                "`%s()` · Group: %s" % (func, group),
                "",
                summary,
                "",
            ]
            if doc.get("when"):
                lines += ["**When to use it.** %s" % doc["when"], ""]
            lines += _parameters_md(spec)
            lines += _generated_md(spec)
            if any(o.get("kind") == "figure" for o in spec.get("outputs", ())):
                lines += [
                    "**Figure quality.** In the advanced parameters, **Figure style** (`nature` or `science`) "
                    "sets journal-style physical size and typography, while **Print resolution (DPI)** sets the PNG "
                    "output resolution (default 300 DPI; range 72 to 1200; use 600 for high-detail line art or "
                    "print).", ""]
            if doc.get("example"):
                lines += ["**Example — %s**" % doc.get("example_title", "Workflow"), ""]
                for i, step in enumerate(doc["example"], 1):
                    lines.append("%d. %s" % (i, step))
                lines.append("")
            if doc.get("result"):
                lines += ["**What you get.** %s" % doc["result"], ""]
            if doc.get("terms"):
                lines += ["**Key terms.**", ""]
                for term in doc["terms"]:
                    if term in GLOSSARY:
                        lines.append("- **%s** — %s" % (term, _term_body(GLOSSARY[term])))
                lines.append("")
            lines += ["**Related tools.** %s" % related_links(func), ""]
            links = " · ".join(_md_link(label, url) for label, url in links_for(func))
            lines += ["**Sources and tutorials.** %s" % links, "", "---", ""]

    lines += [
        "## License and credits",
        "",
        "LCZ4QGIS is developed by Max Anjos and builds on [LCZ4py](%s) and the "
        "[LCZ4r](https://github.com/ByMaxAnjos/LCZ4r) R package. The LCZ scheme comes from "
        "Stewart & Oke (2012); the LCZ4r / LCZ4py workflow is described in Anjos et al. (2025)."
        % LCZ4PY_REPO,
        "",
        "Data products keep their own licences and attribution requirements — check the dataset link on each "
        "tool page before publishing results.",
        "",
    ]
    return "\n".join(lines)
