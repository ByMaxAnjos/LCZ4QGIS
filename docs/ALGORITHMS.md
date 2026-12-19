# LCZ4QGIS — Function guide

LCZ4QGIS brings the [LCZ4py](https://github.com/ByMaxAnjos/LCZ4py) library into QGIS as Processing algorithms. Each algorithm downloads, computes, plots or summarises Local Climate Zone (LCZ) data; the heavy work runs in a separate Python environment so it never conflicts with QGIS's own Python.

> This guide is generated from `lcz4qgis/docs.py`. The same text — summary, example, key terms and links — appears in the **Help** panel of every algorithm in the QGIS Processing Toolbox.

## How to read a tool page

Every tool below follows the same structure:

- **Summary** — what the tool does in one sentence.
- **When to use it** — the decision it helps with and what it needs.
- **Example** — a short step-by-step QGIS workflow you can copy.
- **What you get** — outputs and how to read them.
- **Key terms** — the technical words used on that page, explained simply.
- **Related tools** — the natural next step in the workflow.
- **Sources and tutorials** — LCZ4py source code, English and Portuguese Colab notebooks, and authoritative references.

Figure and table tools can also write a styled **HTML report** when the `Report (HTML)` output is set.

## Before you start

1. **Set up the LCZ4py environment.** Open *Settings › Options › LCZ4QGIS* and install the managed environment, or point to an existing Python 3.10+ interpreter that can import LCZ4py. The LCZ4QGIS `README.md` has the development setup.
2. **Get an LCZ map.** Use one of the tools in *1 - LCZ maps* if you do not already have a GeoTIFF with LCZ classes 1–17 (0 = no data).
3. **Prepare station data when needed.** Tools that start from `Station observations` expect a point layer or table with a date/time column, the measured value column, a station ID column and point geometry (or latitude/longitude fields in the advanced section).
4. **Keep outputs in a project folder.** Cache files in `~/.lcz4r_cache` speed up repeat runs but are not a substitute for saved results.

## Learning paths

If you are new to LCZ analysis, follow one of these short sequences instead of reading all 41 tools first:

1. **Create and describe an LCZ map:** [Get LCZ map (global)](#lcz_get_map) → [Plot LCZ map](#lcz_plot_map) → [Calculate area per LCZ class](#lcz_cal_area) → [Get LCZ parameters (34 morphological and thermal)](#lcz_get_parameters) → [Plot LCZ morphological parameters](#lcz_plot_parameters)
2. **Satellite land surface heat:** [Get land surface temperature (GOES / Sentinel-3 / Landsat)](#lcz_get_lst) → [Surface UHI (LST-based)](#lcz_uhi_surface) → [Plot LCZ vs. continuous variable](#plot_lcz_relationship)
3. **Station air temperature and urban heat island:** [LCZ time series](#lcz_ts) → [Air UHI intensity](#lcz_uhi_intensity) → [Temperature anomalies per LCZ](#lcz_anomaly) → [Anomaly map (interpolated)](#lcz_anomaly_map) → [Diurnal temperature range](#lcz_dtr)
4. **Spatial interpolation of station data:** [Variogram](#lcz_variogram) → [Interpolate air temperature (kriging / RBF / IDW)](#lcz_interp_map) → [Evaluate interpolation (LOOCV / hold-out)](#lcz_interp_eval) → [Interpolate with machine learning + UCP](#lcz_interp_map_plus) → [Evaluate ML interpolation](#lcz_interp_eval_plus) → [Plot interpolated map](#lcz_plot_interp)
5. **Rainfall, drought and climate indices:** [CHIRPS rainfall on the LCZ grid](#lcz_grid_chirps) → [SPI (Standardised Precipitation Index)](#lcz_climate_compute_spi) → [SPEI (Standardised Precipitation-Evapotranspiration Index)](#lcz_climate_compute_spei) → [Drought index (PDSI) on the LCZ grid](#lcz_grid_pdsi) → [Statistics of a gridded stack per LCZ](#lcz_cal_indexes)

## Technical terms

Terms are listed in alphabetical order and reused consistently in the tool pages.

| Term | Meaning |
|---|---|
| **Air temperature** | the temperature measured by weather stations about 2 m above the ground. It is different from satellite land surface temperature. |
| **Anomaly** | the difference between a value and a reference. Here, a station's mean temperature minus the network mean: positive is warmer than average, negative is cooler. |
| **Anthropogenic heat flux** | heat released by human activity (traffic, buildings, industry, metabolism), in watts per square metre (W/m²). |
| **AOD** | a unitless measure of how much sunlight aerosols absorb or scatter in the atmosphere. Higher values mean more haze or smoke. |
| **BSF** | the share of ground covered by buildings (0–1). |
| **Cache** | local copies of downloaded data kept so the next run is faster. LCZ4py stores its cache in ~/.lcz4r_cache. |
| **CDS API** | the free service used to download ERA5 data. It needs a free account and an API key from the CDS website. |
| **CHIRPS** | Climate Hazards Group InfraRed Precipitation with Station data, a quasi-global rainfall dataset at about 5.5 km resolution. |
| **CHM** | vegetation height above the ground, in metres, usually derived from satellite or airborne lidar. |
| **COG** | a GeoTIFF arranged so a server can send only the pixels for your study area, without downloading the whole file. |
| **Colour-blind palette** | an alternative set of LCZ colours designed to stay distinguishable with red–green colour-vision deficiency. It preserves the same class order as the standard palette. |
| **Confidence interval** | a range around an estimate (for example a class mean) that expresses how uncertain it is. A 95% interval is the usual choice. |
| **CONUS** | the contiguous United States, the 48 adjoining states. Alaska, Hawaii and overseas territories are outside this map. |
| **CRS** | the rules that connect raster or vector coordinates to locations on the Earth. Output grids inherit the LCZ map's CRS unless stated otherwise. |
| **Degree hours** | accumulated temperature above (cooling) or below (heating) a base temperature, in °C·h. With hourly data, CDH = sum of max(0, T − base) and HDH = sum of max(0, base − T). |
| **DTR** | the difference between the daily maximum and daily minimum air temperature (Tmax − Tmin), in °C. |
| **Earthdata Login** | NASA's free single sign-on account, required for MERRA-2 downloads. |
| **ERA5-Land** | a ECMWF reanalysis of land-surface climate at about 9–11 km. LCZ4py offers daily data for Latin America and monthly means globally. Variable codes: t2m (2 m air temperature), t2m_max/t2m_min (daily extremes, Latin America only), td2m (2 m dewpoint), u10/v10 (10 m wind components), sp (surface pressure), tp (total precipitation). |
| **External Drift Kriging** | kriging that uses an auxiliary map (here, LCZ class) as a large-scale trend, while station data correct the local values. It can work well when stations are sparse but LCZ explains part of the pattern. |
| **Factsheet** | the public page and GeoTIFF produced by the WUDAPT LCZ Generator for one submission. Its web address contains the submission ID. |
| **GeoTIFF** | a TIFF image that also stores its map projection and pixel coordinates, so GIS software can place it in space. |
| **GHAP** | Global High Air Pollutants, a high-resolution global air-quality dataset distributed through Zenodo. |
| **GHSL** | Global Human Settlement Layer, European Commission JRC datasets describing built-up surface, building height and volume, and population. |
| **GOES** | the US geostationary weather satellite series. Its land-surface temperature product covers the Americas with high time frequency. |
| **Hotspot (Getis-Ord Gi*)** | a local spatial statistic that flags clusters of unusually high values (hot spots) or low values (cold spots) compared with their neighbours, at a chosen confidence level. |
| **HRE** | the mean height of obstacles such as buildings and trees that slow the wind near the ground, in metres. |
| **IDW** | interpolation that gives each station a weight proportional to the inverse of its distance to the prediction point. It is fast and deterministic but does not model spatial correlation. |
| **ISF** | the share of sealed ground (roofs, roads, pavement; 0–1). |
| **Kriging** | a geostatistical interpolation method that uses a variogram to weight nearby stations by spatial correlation. Ordinary kriging estimates the local mean from the stations; external-drift kriging adds LCZ class as a trend. |
| **Landsat** | the NASA/USGS Earth-observation satellite series. Its optical bands are 30 m; thermal data are about 100 m; one satellite revisits every 16 days. |
| **LCZ** | a land-cover and urban-form class from the Stewart & Oke (2012) scheme. Built types are LCZ 1–10; natural cover types are LCZ 11–17 (also written A–G). |
| **LCZ Generator** | the free WUDAPT web application that turns training areas into a peer-reviewable LCZ map and factsheet (https://lcz-generator.rub.de). |
| **LCZ map** | a GeoTIFF whose pixel values are LCZ class codes 1–17. Value 0 means no data. LCZ4QGIS writes it with the official LCZ colour table. |
| **LOOCV** | each station is predicted from all remaining stations in turn. The differences between observed and predicted values estimate the interpolation error. |
| **LST** | the temperature of the ground, roofs or water surface measured by a satellite, in °C or K. It is not the same as the air temperature measured at 2 m by a weather station. |
| **MAE** | the average size of prediction errors, in the same units as the variable. Lower is better. |
| **Mean radiant temperature** | the uniform surface temperature that would give a person the same radiant heat load as the actual surroundings (sun, sky, buildings), in °C. |
| **MERRA-2** | NASA's Modern-Era Retrospective analysis for Research and Applications, Version 2, a global reanalysis that includes aerosol fields. |
| **NDBI** | a spectral index that highlights built-up and impervious surfaces; higher values usually mean more construction. |
| **NDVI** | a spectral index of vegetation greenness and vigour, typically between −1 and +1. Higher values mean denser, healthier vegetation. |
| **NDWI** | a spectral index that highlights open water. LCZ4py also offers the modified version MNDWI, which usually separates water from built-up land better. |
| **OLS** | a linear regression model. It is fast and easy to interpret, but it can only capture linear relationships between predictors and the target. |
| **PCA** | a technique that replaces many correlated predictors with a smaller number of uncorrelated components. |
| **PDSI** | a soil-moisture drought index. Negative values mean drier than normal; roughly −2 to −4 is drought and below −4 is extreme drought. Positive values mean wet conditions. |
| **Percentile** | the value below which a given share of observations falls. For example, the 10th percentile of rural LST is the cool end of the rural distribution. |
| **PET** | the atmospheric demand for water loss through evaporation and plant transpiration, in millimetres. It is the water-demand term in SPEI. |
| **Planetary Computer** | a cloud platform that hosts open geospatial datasets (Sentinel-2, Landsat, land cover, elevation) searchable through a STAC catalogue, without an API key. |
| **PM2.5** | fine particulate matter with a diameter of 2.5 micrometres or less, in micrograms per cubic metre (µg/m³). |
| **Random Forest** | an ensemble of decision trees. It captures non-linear relationships, resists outliers and can rank which predictors matter most; the spread of its trees gives a prediction uncertainty. |
| **RBF** | fits a smooth mathematical surface through the station values. It needs no variogram and works well with roughly 10–200 stations. |
| **Reanalysis** | a gridded climate record produced by running a weather model constrained by many observations. It fills gaps in space and time but is a model product, not a direct measurement at your station. |
| **Reference LCZ** | the class used as the rural baseline in a comparison. LCZ 14 (low plants) is the LCZ4py default; confirm it matches your study area. |
| **Reference period** | the baseline years used to fit a drought or climate index. Indices are comparable only when computed against the same reference period; WMO recommends at least 30 years when available. |
| **Resampling** | how data on a coarse grid are converted to the finer LCZ grid. Average is the default for continuous variables, bilinear smooths, and nearest keeps categorical codes unchanged. |
| **RMSE** | a typical prediction error in the variable's units. It penalises large errors more than MAE; lower is better. |
| **ROI** | the area you want to study, supplied as a polygon layer (or selected features) instead of a city name. |
| **Sentinel-2** | ESA's optical satellite mission with 10–60 m bands and a revisit of about 5 days at the equator. |
| **Sentinel-3** | ESA's satellite mission carrying the SLSTR thermal sensor, which provides near-daily land surface temperature at about 1 km resolution. |
| **SPEI** | a drought index that compares precipitation minus potential evapotranspiration with a long-term reference. Negative values mean water deficit. |
| **SPI** | a precipitation-only drought index in standard deviations from a long-term reference. Negative values mean drier than normal; −1 or below is usually read as dry. |
| **STAC** | a standard way to search satellite scenes by place, date, collection and cloud cover. Planetary Computer uses STAC. |
| **Station data** | a point layer or table of observations. Each row needs a date/time, the measured value, a station ID and coordinates (point geometry, or latitude and longitude fields). |
| **SUHI** | the urban–rural temperature contrast measured from satellite land surface temperature. It is a different quantity from the canopy-layer UHI measured with station air temperature. |
| **SVF** | the fraction of the sky hemisphere visible from a point at ground level. 0 means the sky is fully blocked by buildings or trees; 1 means open sky. |
| **TerraClimate** | a monthly global climate and water-balance dataset at about 4 km resolution, produced by the Climatology Lab (Abatzoglou et al. 2018). |
| **UCP** | measurable descriptors of urban form and cover, such as building height and fraction, vegetation cover and surface roughness. They help explain why LCZ classes behave differently. |
| **UHI** | the warmth of an urban area relative to its rural surroundings. Air UHI uses station air temperature; surface UHI uses satellite LST. |
| **UTCI** | an equivalent temperature (°C) that combines air temperature, wind speed, humidity and mean radiant temperature to describe human thermal stress. |
| **UTFVI** | (LST − mean LST) / mean LST, calculated in Kelvin and grouped into thermal comfort classes. It is used to map the urban thermal environment. |
| **Variogram** | a plot and model of how quickly values become less similar as the distance between stations increases. The fitted model (Spherical, Exponential, Gaussian or Stable) feeds kriging weights. |
| **Web basemap** | background map tiles (for example OpenStreetMap or CARTO) downloaded from the internet and placed under your data. It needs an internet connection and is only a visual reference. |
| **WUDAPT** | World Urban Database and Access Portal Tools, the international community programme behind the LCZ scheme, training data and LCZ Generator. |
| **WUMPOD** | building-morphology layers (building fraction, height, length, land cover) from Patel and Roth, distributed through Zenodo and used for urban canopy parameters. |
| **Zonal statistics** | summary statistics (mean, median, minimum, maximum, spread) of raster values calculated inside each class or zone, here each LCZ class or each station neighbourhood. |

## Tools by group

### 1 - LCZ maps (6 tools)

<a id="lcz_get_map"></a>

#### Get LCZ map (global)

`lcz_get_map()` · Group: 1 - LCZ maps · `LCZ map` — raster, GeoTIFF.

Downloads the global LCZ map and clips it to a city name or a polygon study area.

**When to use it.** Use this first when you do not have an LCZ map yet. You need an internet connection and either a city name (resolved by OpenStreetMap) or a polygon layer. Provide one of the two, never both.

**Example — Create an LCZ map for Berlin**

1. In City, type Berlin (or a name with country, such as São Paulo, Brazil).
2. Leave the area-of-interest field empty. To clip to your own boundary instead, load a polygon layer there and leave City empty.
3. Choose an output path for LCZ map and click Run.

**What you get.** A single-band GeoTIFF with LCZ classes 1–17 (0 = no data), already coloured with the LCZ palette. Only the pixels covering your area are downloaded, so the global file is not saved to your disk.

**Key terms.**

- **LCZ** — a land-cover and urban-form class from the Stewart & Oke (2012) scheme. Built types are LCZ 1–10; natural cover types are LCZ 11–17 (also written A–G).
- **LCZ map** — a GeoTIFF whose pixel values are LCZ class codes 1–17. Value 0 means no data. LCZ4QGIS writes it with the official LCZ colour table.
- **GeoTIFF** — a TIFF image that also stores its map projection and pixel coordinates, so GIS software can place it in space.
- **COG** — a GeoTIFF arranged so a server can send only the pixels for your study area, without downloading the whole file.
- **ROI** — the area you want to study, supplied as a polygon layer (or selected features) instead of a city name.

**Related tools.** [Plot LCZ map](#lcz_plot_map), [Calculate area per LCZ class](#lcz_cal_area), [Get LCZ parameters (34 morphological and thermal)](#lcz_get_parameters)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_get_map.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/01_map_acquisition.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/01_map_acquisition.pt.ipynb) · [WUDAPT — LCZ scheme](https://www.wudapt.org/) · [Global LCZ map archive (Zenodo)](https://zenodo.org/records/8419340) · [Stewart & Oke (2012), the LCZ scheme](https://doi.org/10.1175/BAMS-D-11-00019.1)

---

<a id="lcz_get_map_euro"></a>

#### Get LCZ map (Europe, 100 m)

`lcz_get_map_euro()` · Group: 1 - LCZ maps · `LCZ map` — raster, GeoTIFF.

Downloads the European LCZ map at 100 m resolution and clips it to your city or polygon.

**When to use it.** Use this for study areas inside Europe when you want the regional European map instead of the global one. For areas outside Europe, use Get LCZ map (global).

**Example — Map a European city**

1. In City, type Paris (or another European city).
2. Leave the area-of-interest field empty, or provide a polygon layer covering a European area and leave City empty.
3. Set the output path for LCZ map and click Run.

**What you get.** A clipped GeoTIFF with LCZ classes 1–17 (0 = no data). If the study area falls outside the European map, the tool stops and asks you to use the global map instead.

**Key terms.**

- **LCZ map** — a GeoTIFF whose pixel values are LCZ class codes 1–17. Value 0 means no data. LCZ4QGIS writes it with the official LCZ colour table.
- **GeoTIFF** — a TIFF image that also stores its map projection and pixel coordinates, so GIS software can place it in space.
- **ROI** — the area you want to study, supplied as a polygon layer (or selected features) instead of a city name.

**Related tools.** [Plot LCZ map](#lcz_plot_map), [Calculate area per LCZ class](#lcz_cal_area), [Get LCZ parameters (34 morphological and thermal)](#lcz_get_parameters)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_get_map_euro.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/01_map_acquisition.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/01_map_acquisition.pt.ipynb) · [European LCZ map archive (Zenodo)](https://zenodo.org/records/10835692) · [WUDAPT — LCZ scheme](https://www.wudapt.org/)

---

<a id="lcz_get_map_usa"></a>

#### Get LCZ map (contiguous USA, CONUS)

`lcz_get_map_usa()` · Group: 1 - LCZ maps · `LCZ map` — raster, GeoTIFF.

Downloads the LCZ map for the contiguous United States (CONUS) and clips it to your city or polygon.

**When to use it.** Use this only for study areas in the contiguous 48 states. Alaska, Hawaii and other regions need Get LCZ map (global).

**Example — Map a city in the contiguous USA**

1. In City, type Chicago (or another city in the contiguous USA).
2. Leave the area-of-interest field empty, or use a polygon layer inside CONUS and leave City empty.
3. Set the output path for LCZ map and click Run.

**What you get.** A clipped GeoTIFF with LCZ classes 1–17 (0 = no data). Areas outside CONUS are rejected with a message pointing to the global map.

**Key terms.**

- **CONUS** — the contiguous United States, the 48 adjoining states. Alaska, Hawaii and overseas territories are outside this map.
- **LCZ map** — a GeoTIFF whose pixel values are LCZ class codes 1–17. Value 0 means no data. LCZ4QGIS writes it with the official LCZ colour table.
- **ROI** — the area you want to study, supplied as a polygon layer (or selected features) instead of a city name.
- **GeoTIFF** — a TIFF image that also stores its map projection and pixel coordinates, so GIS software can place it in space.

**Related tools.** [Plot LCZ map](#lcz_plot_map), [Calculate area per LCZ class](#lcz_cal_area), [Get LCZ map (global)](#lcz_get_map)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_get_map_usa.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/01_map_acquisition.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/01_map_acquisition.pt.ipynb) · [CONUS LCZ map archive (Zenodo)](https://zenodo.org/records/10835692) · [WUDAPT — LCZ scheme](https://www.wudapt.org/)

---

<a id="lcz_get_map_generator"></a>

#### Get LCZ map (LCZ Generator)

`lcz_get_map_generator()` · Group: 1 - LCZ maps · `LCZ map` — raster, GeoTIFF.

Downloads an LCZ map that you created in the WUDAPT LCZ Generator, using its factsheet ID.

**When to use it.** Use this when you have already submitted training areas to the LCZ Generator and want the resulting map in QGIS. The ID is the long code in the factsheet web address.

**Example — Bring your LCZ Generator map into QGIS**

1. Open your map on lcz-generator.rub.de/factsheets/ and copy the ID from the address.
2. Paste the ID into LCZ Generator id. Leave Band as lczFilter to use the filtered map, or set it to lcz for the unfiltered band.
3. Set the output path for LCZ map and click Run.

**What you get.** A single-band GeoTIFF with LCZ classes 1–17 (0 = no data), ready for plotting and analysis. The default lczFilter band removes isolated pixels; lcz keeps the original classification.

**Key terms.**

- **LCZ Generator** — the free WUDAPT web application that turns training areas into a peer-reviewable LCZ map and factsheet (https://lcz-generator.rub.de).
- **WUDAPT** — World Urban Database and Access Portal Tools, the international community programme behind the LCZ scheme, training data and LCZ Generator.
- **Factsheet** — the public page and GeoTIFF produced by the WUDAPT LCZ Generator for one submission. Its web address contains the submission ID.
- **LCZ map** — a GeoTIFF whose pixel values are LCZ class codes 1–17. Value 0 means no data. LCZ4QGIS writes it with the official LCZ colour table.

**Related tools.** [Plot LCZ map](#lcz_plot_map), [Calculate area per LCZ class](#lcz_cal_area), [Get LCZ parameters (34 morphological and thermal)](#lcz_get_parameters)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_get_map_generator.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/01_map_acquisition.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/01_map_acquisition.pt.ipynb) · [LCZ Generator](https://lcz-generator.rub.de/) · [LCZ Generator factsheets](https://lcz-generator.rub.de/factsheets/) · [Demuzere et al. (2021), LCZ Generator paper](https://doi.org/10.3389/fenvs.2021.637455)

---

<a id="lcz_get_meta_tree"></a>

#### Get canopy height (Meta global tree height)

`lcz_get_meta_tree()` · Group: 1 - LCZ maps · `Canopy height` — raster, GeoTIFF.

Downloads the Meta/WRI global canopy-height map (CHM v2) clipped to your city or polygon.

**When to use it.** Use this when you need vegetation height as an environmental covariate, for example to compare tree cover across LCZ classes. It is not an LCZ map. The default 10 m resolution is a practical balance; finer resolutions produce much larger files.

**Example — Get canopy height for a city**

1. In City, type Juiz de Fora and leave the area-of-interest field empty.
2. Keep Resolution (m) at 10 (or raise it to 20 for a lighter file).
3. Set the output path for Canopy height and click Run.

**What you get.** A GeoTIFF of canopy height in metres (255 = no data), aligned to your study area. Use it with Plot LCZ vs. continuous variable to compare vegetation height between LCZ classes.

**Key terms.**

- **CHM** — vegetation height above the ground, in metres, usually derived from satellite or airborne lidar.
- **GeoTIFF** — a TIFF image that also stores its map projection and pixel coordinates, so GIS software can place it in space.
- **ROI** — the area you want to study, supplied as a polygon layer (or selected features) instead of a city name.
- **LCZ map** — a GeoTIFF whose pixel values are LCZ class codes 1–17. Value 0 means no data. LCZ4QGIS writes it with the official LCZ colour table.

**Related tools.** [Plot LCZ vs. continuous variable](#plot_lcz_relationship), [Get Urban Canopy Parameters (GHSL, WUMPOD, vegetation)](#lcz_get_ucp), [Get LCZ parameters (34 morphological and thermal)](#lcz_get_parameters)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_get_meta_tree.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/06_urban_canopy_parameters.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/06_urban_canopy_parameters.pt.ipynb) · [Meta/WRI Canopy Height Map v2 (AWS Open Data)](https://registry.opendata.aws/dataforgood-fb-forestsv2/)

---

<a id="lcz_clear_cache"></a>

#### Clear LCZ4py cache

`lcz_clear_cache()` · Group: 1 - LCZ maps · No output dataset. This tool deletes cached files.

Deletes the local LCZ4py cache of geocoded boundaries and clipped rasters.

**When to use it.** Use this when a cached study-area boundary or clipped map seems outdated, or when you want to force a city map to be downloaded again. It does not change your settings, saved LCZ maps or results, and it takes no inputs.

**Example — Force a fresh download of a city map**

1. Make sure the outputs you want to keep are saved in your project folder, not only in the cache.
2. Run Clear LCZ4py cache with no inputs.

**What you get.** The study_area_* and clipped_* files in the root of ~/.lcz4r_cache are removed. Other caches (LST stacks, gridded data, UCP) are not removed by this tool; delete those files or subfolders by hand if needed. The next map download needs internet access and may take longer than a cached run.

**Key terms.**

- **Cache** — local copies of downloaded data kept so the next run is faster. LCZ4py stores its cache in ~/.lcz4r_cache.

**Related tools.** [Get LCZ map (global)](#lcz_get_map), [Get land surface temperature (GOES / Sentinel-3 / Landsat)](#lcz_get_lst), [CHIRPS rainfall on the LCZ grid](#lcz_grid_chirps)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_get_map.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/01_map_acquisition.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/01_map_acquisition.pt.ipynb) · [LCZ4py repository](https://github.com/ByMaxAnjos/LCZ4py)

---

### 2 - Visualisation and area (5 tools)

<a id="lcz_plot_map"></a>

#### Plot LCZ map

`lcz_plot_map()` · Group: 2 - Visualisation and area · `Figure (PNG)` — figure, PNG.

Creates a publication-ready map of an LCZ raster, or of a continuous stack such as LST, with legend and cartographic elements.

**When to use it.** Use this after obtaining an LCZ map (or an LST stack) when you need a clean figure for a report or paper. Data type Auto recognises LCZ class codes and float stacks; override it only if detection is wrong.

**Example — Make a journal-style map of Berlin**

1. Connect your Berlin LCZ map to LCZ map.
2. Keep Data type as auto, Scale bar and North arrow on, and tick Use colour-blind palette if the figure will be printed or read under colour-vision deficiency.
3. Open Title and type Local Climate Zones of Berlin; set Figure style to nature.
4. Choose a path for Figure (PNG) and click Run.

**What you get.** A high-resolution figure with the LCZ legend, title and cartographic elements. Scale bar and north arrow need a projected CRS; geographic layers (latitude/longitude) skip the scale bar automatically. Float stacks show a continuous colour bar instead of the class legend.

**Key terms.**

- **LCZ map** — a GeoTIFF whose pixel values are LCZ class codes 1–17. Value 0 means no data. LCZ4QGIS writes it with the official LCZ colour table.
- **LST** — the temperature of the ground, roofs or water surface measured by a satellite, in °C or K. It is not the same as the air temperature measured at 2 m by a weather station.
- **Colour-blind palette** — an alternative set of LCZ colours designed to stay distinguishable with red–green colour-vision deficiency. It preserves the same class order as the standard palette.
- **CRS** — the rules that connect raster or vector coordinates to locations on the Earth. Output grids inherit the LCZ map's CRS unless stated otherwise.

**Related tools.** [Calculate area per LCZ class](#lcz_cal_area), [Get LCZ parameters (34 morphological and thermal)](#lcz_get_parameters), [Plot LCZ morphological parameters](#lcz_plot_parameters)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_plot_map.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/02_visualization_area_stats.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/02_visualization_area_stats.pt.ipynb) · [Anjos et al. (2025), LCZ4r / LCZ4py workflow paper](https://www.nature.com/articles/s41598-025-92000-0) · [Stewart & Oke (2012), the LCZ scheme](https://doi.org/10.1175/BAMS-D-11-00019.1)

---

<a id="lcz_cal_area"></a>

#### Calculate area per LCZ class

`lcz_cal_area()` · Group: 2 - Visualisation and area · `Table (CSV)` — table, CSV; `Figure (PNG)` — figure, PNG.

Calculates the area and percentage share of each LCZ class and draws a bar, pie or donut chart.

**When to use it.** Use this to describe how much of a city or neighbourhood belongs to each LCZ class. It needs an LCZ map; no station data are involved.

**Example — Compare LCZ shares in a city**

1. Connect the LCZ map to LCZ map.
2. Set Chart type to bar (or pie / donut) and tick Use colour-blind palette if needed.
3. Set paths for Table (CSV) and Figure (PNG), then click Run.

**What you get.** A CSV table with area (km²) and share (%) for every LCZ class present, plus a chart using the LCZ colours. For geographic rasters, cell area is computed from each row's true latitude; for projected rasters, from the pixel size in the CRS unit.

**Key terms.**

- **LCZ map** — a GeoTIFF whose pixel values are LCZ class codes 1–17. Value 0 means no data. LCZ4QGIS writes it with the official LCZ colour table.
- **Colour-blind palette** — an alternative set of LCZ colours designed to stay distinguishable with red–green colour-vision deficiency. It preserves the same class order as the standard palette.
- **CRS** — the rules that connect raster or vector coordinates to locations on the Earth. Output grids inherit the LCZ map's CRS unless stated otherwise.

**Related tools.** [Plot LCZ map](#lcz_plot_map), [Plot LCZ vs. continuous variable](#plot_lcz_relationship), [Statistics of spectral indices per LCZ](#lcz_cal_indices)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_cal_area.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/02_visualization_area_stats.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/02_visualization_area_stats.pt.ipynb) · [Stewart & Oke (2012), the LCZ scheme](https://doi.org/10.1175/BAMS-D-11-00019.1)

---

<a id="lcz_plot_parameters"></a>

#### Plot LCZ morphological parameters

`lcz_plot_parameters()` · Group: 2 - Visualisation and area · `Figure (PNG)` — figure, PNG.

Plots maps of the LCZ parameter stack created by Get LCZ parameters, or comparison charts for a spectral-index stack.

**When to use it.** Use this after Get LCZ parameters to visualise one parameter, a chosen subset, or all parameters. The Map chart type is the workflow supported in this QGIS dialog. The scatter, radar and correlation chart types in LCZ4py require extra arguments (an LCZ map and, for scatter, the two indices) that this version of the dialog does not expose; use LCZ4py directly from Python for those charts.

**Example — Map sky view factor for a city**

1. Connect the GeoTIFF produced by Get LCZ parameters to Parameters stack.
2. In Parameters, select svf_mean (leave empty and tick Plot all parameters to map every band).
3. Keep Chart type as map and Facet panels on; choose a Figure style and output path.
4. Click Run.

**What you get.** One figure per selected parameter (extra files are saved next to the chosen output with _2, _3 … suffixes), or one faceted figure when Facet panels is ticked. The default LCZ4py renderer is static Matplotlib, so no browser or extra service is needed.

**Key terms.**

- **LCZ map** — a GeoTIFF whose pixel values are LCZ class codes 1–17. Value 0 means no data. LCZ4QGIS writes it with the official LCZ colour table.
- **SVF** — the fraction of the sky hemisphere visible from a point at ground level. 0 means the sky is fully blocked by buildings or trees; 1 means open sky.
- **Colour-blind palette** — an alternative set of LCZ colours designed to stay distinguishable with red–green colour-vision deficiency. It preserves the same class order as the standard palette.

**Related tools.** [Get LCZ parameters (34 morphological and thermal)](#lcz_get_parameters), [Get Urban Canopy Parameters (GHSL, WUMPOD, vegetation)](#lcz_get_ucp), [Statistics of spectral indices per LCZ](#lcz_cal_indices)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_plot_parameters.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/03_morphological_parameters.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/03_morphological_parameters.pt.ipynb) · [Stewart & Oke (2012), LCZ parameter ranges](https://doi.org/10.1175/BAMS-D-11-00019.1)

---

<a id="plot_lcz_relationship"></a>

#### Plot LCZ vs. continuous variable

`plot_lcz_relationship()` · Group: 2 - Visualisation and area · `Figure (PNG)` — figure, PNG.

Compares a continuous raster, such as LST, rainfall or canopy height, across LCZ classes with a box, violin, scatter or heatmap chart.

**When to use it.** Use this when you have an LCZ map and a single-band raster on the same area (it can be reprojected automatically). It answers questions such as: are dense-tree LCZs cooler than compact built LCZs?

**Example — Compare LST between LCZ classes**

1. Connect the LCZ map and a single-band LST raster for one date (export one band if your stack has several dates).
2. Set Variable name to LST and Units to °C.
3. Choose Chart type box, a Figure style and an output path, then click Run.

**What you get.** A chart showing the distribution (box or violin), per-pixel scatter with fit, or aggregated heatmap of the variable for each LCZ class. Scatter adds an OLS fit with R² and p-value; the variable raster is resampled to the LCZ grid before comparison.

**Key terms.**

- **LCZ map** — a GeoTIFF whose pixel values are LCZ class codes 1–17. Value 0 means no data. LCZ4QGIS writes it with the official LCZ colour table.
- **LST** — the temperature of the ground, roofs or water surface measured by a satellite, in °C or K. It is not the same as the air temperature measured at 2 m by a weather station.
- **OLS** — a linear regression model. It is fast and easy to interpret, but it can only capture linear relationships between predictors and the target.
- **Zonal statistics** — summary statistics (mean, median, minimum, maximum, spread) of raster values calculated inside each class or zone, here each LCZ class or each station neighbourhood.

**Related tools.** [Plot LCZ map](#lcz_plot_map), [Calculate area per LCZ class](#lcz_cal_area), [Statistics of a gridded stack per LCZ](#lcz_cal_indexes)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/plot_lcz_relationship.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/07_gridded_climate_environment.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/07_gridded_climate_environment.pt.ipynb) · [Anjos et al. (2025), LCZ4r / LCZ4py workflow paper](https://www.nature.com/articles/s41598-025-92000-0)

---

<a id="plot_grid_only"></a>

#### Plot polygon grid

`plot_grid_only()` · Group: 2 - Visualisation and area · `Figure (PNG)` — figure, PNG.

Draws a polygon or point grid layer coloured by a numeric or categorical field, optionally over a web basemap.

**When to use it.** Use this for any grid, mesh or boundary layer, inside or outside LCZ analysis: municipal units, gridded climate cells, LCZ polygons, and so on. A web basemap is optional and needs internet access.

**Example — Map municipal rainfall totals**

1. Connect a polygon layer of municipalities to Grid (polygons).
2. In Colour by field, choose the rainfall column (numeric columns get a colour bar, text columns a legend).
3. Set Colormap to Blues, optionally tick Add web basemap, and set Title and the output path.
4. Click Run.

**What you get.** A map figure of the layer with a legend or colour bar. If the basemap cannot be loaded, the figure is still produced with a warning; no basemap tiles are embedded in the project.

**Key terms.**

- **Web basemap** — background map tiles (for example OpenStreetMap or CARTO) downloaded from the internet and placed under your data. It needs an internet connection and is only a visual reference.
- **CRS** — the rules that connect raster or vector coordinates to locations on the Earth. Output grids inherit the LCZ map's CRS unless stated otherwise.
- **Zonal statistics** — summary statistics (mean, median, minimum, maximum, spread) of raster values calculated inside each class or zone, here each LCZ class or each station neighbourhood.

**Related tools.** [Statistics of a gridded stack per LCZ](#lcz_cal_indexes), [Plot interpolated map](#lcz_plot_interp), [Plot LCZ map](#lcz_plot_map)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/plot_grid_only.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/07_gridded_climate_environment.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/07_gridded_climate_environment.pt.ipynb) · [contextily documentation (basemaps)](https://contextily.readthedocs.io/)

---

### 3 - Morphological parameters (2 tools)

<a id="lcz_get_parameters"></a>

#### Get LCZ parameters (34 morphological and thermal)

`lcz_get_parameters()` · Group: 3 - Morphological parameters · `Parameters stack` — raster, GeoTIFF; `Parameters (polygons)` — vector, GeoPackage (optional).

Assigns 34 morphological and thermal LCZ parameters, such as sky view factor, roughness length and building height, to every pixel using its LCZ class.

**When to use it.** Use this after creating an LCZ map when you need the standard LCZ parameter table as rasters or polygons. Values come from the published LCZ lookup table for each class, not from local measurements. Leave Parameters empty to output all 34.

**Example — Create a parameter stack and per-class polygons**

1. Connect the LCZ map to LCZ map (GeoTIFF, classes 1–17).
2. In Parameters to keep, select a few names such as svf_mean and z0; leave empty to keep all 34.
3. Set the output for Parameters stack. Optionally set Parameters (polygons) to also get one polygon per LCZ class.
4. Click Run.

**What you get.** A multi-band GeoTIFF with named bands. When you keep all 34 parameters, the stack also includes the LCZ class band (35 bands); when you select a subset, the output contains just the selected parameters. If requested, a polygon layer gives one feature per LCZ class with parameter values as attributes.

**Key terms.**

- **LCZ map** — a GeoTIFF whose pixel values are LCZ class codes 1–17. Value 0 means no data. LCZ4QGIS writes it with the official LCZ colour table.
- **SVF** — the fraction of the sky hemisphere visible from a point at ground level. 0 means the sky is fully blocked by buildings or trees; 1 means open sky.
- **UCP** — measurable descriptors of urban form and cover, such as building height and fraction, vegetation cover and surface roughness. They help explain why LCZ classes behave differently.
- **LCZ** — a land-cover and urban-form class from the Stewart & Oke (2012) scheme. Built types are LCZ 1–10; natural cover types are LCZ 11–17 (also written A–G).

**Related tools.** [Plot LCZ morphological parameters](#lcz_plot_parameters), [Get Urban Canopy Parameters (GHSL, WUMPOD, vegetation)](#lcz_get_ucp), [Anthropogenic heat flux](#lcz_anthropogenic_heat)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_get_parameters.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/03_morphological_parameters.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/03_morphological_parameters.pt.ipynb) · [Stewart & Oke (2012), LCZ parameter ranges](https://doi.org/10.1175/BAMS-D-11-00019.1) · [Anjos et al. (2025), LCZ4r / LCZ4py workflow paper](https://www.nature.com/articles/s41598-025-92000-0)

---

<a id="lcz_get_ucp"></a>

#### Get Urban Canopy Parameters (GHSL, WUMPOD, vegetation)

`lcz_get_ucp()` · Group: 3 - Morphological parameters · `UCP stack` — raster, GeoTIFF (optional); `Values at stations (CSV)` — table, CSV (optional).

Downloads and aligns Urban Canopy Parameters (UCPs) — building height and fraction, vegetation cover and roughness — to your LCZ map.

**When to use it.** Use this when you need urban-form covariates, for example as predictors for Interpolate with machine learning + UCP. You need internet access; raw layers are cached in ~/.lcz4r_cache/ucp. Without stations you get a raster stack; with stations you get a CSV of values at station points instead.

**Example — Build a UCP raster stack for a city**

1. Connect the LCZ map to LCZ map. Leave Stations (points, optional) empty for a raster stack.
2. Keep GHSL, WUMPOD, Vegetation and Directional parameters ticked for a complete stack, or untick layers you do not need.
3. Set the output path for UCP stack and click Run.

**What you get.** With no stations: a multi-band UCP GeoTIFF aligned to the LCZ map. With a point layer in Stations: a CSV table with UCP values at each station; a raster stack is not produced in that mode. Expect large downloads on the first run.

**Key terms.**

- **UCP** — measurable descriptors of urban form and cover, such as building height and fraction, vegetation cover and surface roughness. They help explain why LCZ classes behave differently.
- **GHSL** — Global Human Settlement Layer, European Commission JRC datasets describing built-up surface, building height and volume, and population.
- **WUMPOD** — building-morphology layers (building fraction, height, length, land cover) from Patel and Roth, distributed through Zenodo and used for urban canopy parameters.
- **CHM** — vegetation height above the ground, in metres, usually derived from satellite or airborne lidar.

**Related tools.** [Plot LCZ morphological parameters](#lcz_plot_parameters), [Interpolate with machine learning + UCP](#lcz_interp_map_plus), [Get LCZ parameters (34 morphological and thermal)](#lcz_get_parameters)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_get_ucp.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/06_urban_canopy_parameters.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/06_urban_canopy_parameters.pt.ipynb) · [GHSL — Global Human Settlement Layer (European Commission JRC)](https://human-settlement.emergency.copernicus.eu/) · [WUMPOD layers (Zenodo)](https://zenodo.org/records/10039127)

---

### 4 - Remote sensing (4 tools)

<a id="lcz_get_lst"></a>

#### Get land surface temperature (GOES / Sentinel-3 / Landsat)

`lcz_get_lst()` · Group: 4 - Remote sensing · `LST stack` — raster, GeoTIFF.

Builds a daily Land Surface Temperature (LST) stack aligned to your LCZ map from GOES, Sentinel-3 or Landsat.

**When to use it.** Use this when you need satellite surface temperature for Surface UHI or for comparison with LCZ classes. Choose the source by region and resolution: GOES covers the Americas at roughly 2 km, Sentinel-3 is global at about 1 km, and Landsat is finer but has a longer revisit gap. Use both to let GOES cover the Americas and Sentinel-3 fill the remaining days.

**Example — Get ten days of summer LST for São Paulo**

1. Connect your LCZ map to LCZ map.
2. Set Source to sentinel3, Start date to 2024-07-01 and End date to 2024-07-10.
3. Keep Units as C, choose a path for LST stack and click Run.

**What you get.** A multi-band GeoTIFF in °C (or K), one band per usable date, named by date. Pixels without a valid scene are NoData. Target hour selects the daytime overpass for GOES and is ignored for Sentinel-3. Cached downloads make repeat runs faster.

**Key terms.**

- **LST** — the temperature of the ground, roofs or water surface measured by a satellite, in °C or K. It is not the same as the air temperature measured at 2 m by a weather station.
- **GOES** — the US geostationary weather satellite series. Its land-surface temperature product covers the Americas with high time frequency.
- **Sentinel-3** — ESA's satellite mission carrying the SLSTR thermal sensor, which provides near-daily land surface temperature at about 1 km resolution.
- **Landsat** — the NASA/USGS Earth-observation satellite series. Its optical bands are 30 m; thermal data are about 100 m; one satellite revisits every 16 days.
- **STAC** — a standard way to search satellite scenes by place, date, collection and cloud cover. Planetary Computer uses STAC.

**Related tools.** [Surface UHI (LST-based)](#lcz_uhi_surface), [Plot LCZ map](#lcz_plot_map), [Plot LCZ vs. continuous variable](#plot_lcz_relationship)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_get_lst.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/04_remote_sensing_lst_pc.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/04_remote_sensing_lst_pc.pt.ipynb) · [Sentinel-3 SLSTR LST on Planetary Computer](https://planetarycomputer.microsoft.com/dataset/sentinel-3-slstr-lst-l2-netcdf) · [Landsat Collection 2 on Planetary Computer](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l2) · [Voogt & Oke (2003), thermal remote sensing of urban climates](<https://doi.org/10.1016/S0034-4257(03)00079-8>)

---

<a id="lcz_get_planetary_computer"></a>

#### Get Planetary Computer imagery

`lcz_get_planetary_computer()` · Group: 4 - Remote sensing · `Imagery stack` — raster, GeoTIFF.

Downloads Sentinel-2, Landsat, land-cover, elevation and other Microsoft Planetary Computer layers, cropped and aligned to your LCZ map.

**When to use it.** Use this to obtain the optical bands needed for spectral indices (NDVI, NDBI, NDWI), or static layers such as land cover and elevation. Planetary Computer is free and anonymous. Time-varying collections need a start and end date; static collections ignore dates.

**Example — Download a cloud-free summer Sentinel-2 stack**

1. Connect your LCZ map to LCZ map.
2. Set Collection to sentinel-2-l2a, Start date to 2024-06-01 and End date to 2024-08-31.
3. Keep Max cloud cover (%) at 30 (or lower it to 20 for cleaner scenes).
4. Set Assets/bands only if you need extra bands, for example B11 for NDBI and MNDWI. Choose the output path and click Run.

**What you get.** A multi-band GeoTIFF where each band is named after the asset key (for example B04, B03, B02, B08). Default assets are chosen per collection. Use the stack directly in Compute spectral indices.

**Key terms.**

- **Planetary Computer** — a cloud platform that hosts open geospatial datasets (Sentinel-2, Landsat, land cover, elevation) searchable through a STAC catalogue, without an API key.
- **STAC** — a standard way to search satellite scenes by place, date, collection and cloud cover. Planetary Computer uses STAC.
- **Sentinel-2** — ESA's optical satellite mission with 10–60 m bands and a revisit of about 5 days at the equator.
- **Landsat** — the NASA/USGS Earth-observation satellite series. Its optical bands are 30 m; thermal data are about 100 m; one satellite revisits every 16 days.
- **Resampling** — how data on a coarse grid are converted to the finer LCZ grid. Average is the default for continuous variables, bilinear smooths, and nearest keeps categorical codes unchanged.

**Related tools.** [Compute spectral indices](#lcz_get_indices), [Plot LCZ morphological parameters](#lcz_plot_parameters), [Get land surface temperature (GOES / Sentinel-3 / Landsat)](#lcz_get_lst)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_get_planetary_computer.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/04_remote_sensing_lst_pc.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/04_remote_sensing_lst_pc.pt.ipynb) · [Planetary Computer datasets](https://planetarycomputer.microsoft.com/dataset/) · [Sentinel-2 Level-2A on Planetary Computer](https://planetarycomputer.microsoft.com/dataset/sentinel-2-l2a) · [STAC specification](https://stacspec.org/)

---

<a id="lcz_get_indices"></a>

#### Compute spectral indices

`lcz_get_indices()` · Group: 4 - Remote sensing · `Indices stack` — raster, GeoTIFF.

Computes spectral indices such as NDVI, NDBI and NDWI from a Planetary Computer imagery stack, keeping the LCZ grid.

**When to use it.** Use this after Get Planetary Computer imagery. Each index needs specific bands: NDVI needs red and near-infrared (B04 and B08 for Sentinel-2), while NDBI and MNDWI also need short-wave infrared (B11). Check that the input stack contains those bands.

**Example — Compute vegetation, built-up and water indices**

1. Connect the Sentinel-2 stack from Get Planetary Computer imagery to Imagery stack.
2. In Indices, keep NDVI, NDBI and NDWI selected, or add EVI and others as needed.
3. Set the output path for Indices stack and click Run.

**What you get.** A multi-band GeoTIFF with one band per requested index, named by index. Pixels outside the LCZ footprint or missing in the source stay NoData. Use the stack in Statistics of spectral indices per LCZ or Plot LCZ morphological parameters.

**Key terms.**

- **NDVI** — a spectral index of vegetation greenness and vigour, typically between −1 and +1. Higher values mean denser, healthier vegetation.
- **NDBI** — a spectral index that highlights built-up and impervious surfaces; higher values usually mean more construction.
- **NDWI** — a spectral index that highlights open water. LCZ4py also offers the modified version MNDWI, which usually separates water from built-up land better.
- **Sentinel-2** — ESA's optical satellite mission with 10–60 m bands and a revisit of about 5 days at the equator.
- **Landsat** — the NASA/USGS Earth-observation satellite series. Its optical bands are 30 m; thermal data are about 100 m; one satellite revisits every 16 days.

**Related tools.** [Get Planetary Computer imagery](#lcz_get_planetary_computer), [Statistics of spectral indices per LCZ](#lcz_cal_indices), [Plot LCZ vs. continuous variable](#plot_lcz_relationship)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_get_indices.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/05_spectral_indices.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/05_spectral_indices.pt.ipynb) · [USGS — Landsat spectral indices](https://www.usgs.gov/landsat-missions/landsat-surface-reflectance-derived-spectral-indices)

---

<a id="lcz_cal_indices"></a>

#### Statistics of spectral indices per LCZ

`lcz_cal_indices()` · Group: 4 - Remote sensing · `Table (CSV)` — table, CSV; `Figure (PNG)` — figure, PNG.

Summarises each spectral index by LCZ class and plots box or bar charts with a statistics table.

**When to use it.** Use this after Compute spectral indices, with the same LCZ map. It shows whether, for example, NDVI or NDBI differs consistently among LCZ classes.

**Example — Compare NDVI across LCZ classes**

1. Connect the LCZ map and the spectral-index stack to Indices stack.
2. Leave Indices empty to use every band, or list only NDVI, NDBI.
3. Set Chart type to box (or bar / both), choose a Figure style and output paths for Table (CSV) and Figure (PNG).
4. Click Run.

**What you get.** A long-format CSV table with one row per index and LCZ class (count, mean, median, standard deviation, minimum, maximum, quartiles and 95% confidence limits), plus box or bar charts. Box plots show the full distribution; bars show class means with confidence intervals.

**Key terms.**

- **NDVI** — a spectral index of vegetation greenness and vigour, typically between −1 and +1. Higher values mean denser, healthier vegetation.
- **NDBI** — a spectral index that highlights built-up and impervious surfaces; higher values usually mean more construction.
- **NDWI** — a spectral index that highlights open water. LCZ4py also offers the modified version MNDWI, which usually separates water from built-up land better.
- **Confidence interval** — a range around an estimate (for example a class mean) that expresses how uncertain it is. A 95% interval is the usual choice.
- **Zonal statistics** — summary statistics (mean, median, minimum, maximum, spread) of raster values calculated inside each class or zone, here each LCZ class or each station neighbourhood.

**Related tools.** [Compute spectral indices](#lcz_get_indices), [Plot LCZ vs. continuous variable](#plot_lcz_relationship), [Statistics of a gridded stack per LCZ](#lcz_cal_indexes)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_cal_indices.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/05_spectral_indices.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/05_spectral_indices.pt.ipynb) · [USGS — Landsat spectral indices](https://www.usgs.gov/landsat-missions/landsat-surface-reflectance-derived-spectral-indices)

---

### 5 - Gridded climate and environment (7 tools)

<a id="lcz_grid_chirps"></a>

#### CHIRPS rainfall on the LCZ grid

`lcz_grid_chirps()` · Group: 5 - Gridded climate and environment · `Rainfall stack` — raster, GeoTIFF.

Downloads CHIRPS rainfall (monthly, daily or annual) and resamples it onto your LCZ grid.

**When to use it.** Use this for rainfall context, water balance or as input to SPI. CHIRPS is quasi-global at about 5.5 km. Set the time step, years and optional months; leave Months empty for all twelve.

**Example — Download monthly rainfall for early 2023**

1. Connect your LCZ map to LCZ map.
2. Set Resolution to monthly, Years to 2023 and Months to 1,2.
3. Keep Resampling as average, choose the output path for Rainfall stack and click Run.

**What you get.** A multi-band GeoTIFF in millimetres, one band per month (or day/year), with band names as ISO dates. Use Statistics of a gridded stack per LCZ to summarise it by LCZ class, or Plot LCZ vs. continuous variable after exporting a single band.

**Key terms.**

- **CHIRPS** — Climate Hazards Group InfraRed Precipitation with Station data, a quasi-global rainfall dataset at about 5.5 km resolution.
- **Resampling** — how data on a coarse grid are converted to the finer LCZ grid. Average is the default for continuous variables, bilinear smooths, and nearest keeps categorical codes unchanged.
- **LCZ map** — a GeoTIFF whose pixel values are LCZ class codes 1–17. Value 0 means no data. LCZ4QGIS writes it with the official LCZ colour table.

**Related tools.** [Statistics of a gridded stack per LCZ](#lcz_cal_indexes), [Plot LCZ vs. continuous variable](#plot_lcz_relationship), [SPI (Standardised Precipitation Index)](#lcz_climate_compute_spi)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_grid_chirps.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/07_gridded_climate_environment.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/07_gridded_climate_environment.pt.ipynb) · [CHIRPS rainfall data (UC Santa Barbara)](https://www.chc.ucsb.edu/data/chirps) · [Funk et al. (2015), CHIRPS dataset paper](https://doi.org/10.1038/sdata.2015.66)

---

<a id="lcz_grid_era5"></a>

#### ERA5-Land daily on the LCZ grid (Latin America)

`lcz_grid_era5()` · Group: 5 - Gridded climate and environment · `ERA5 stack` — raster, GeoTIFF.

Downloads ERA5-Land daily climate variables for Latin America (no account needed) and aligns them to your LCZ grid.

**When to use it.** Use this for daily climate variables over Latin America. It needs no credentials. For any other region, or for monthly means worldwide, use ERA5 on the LCZ grid (global, CDS API) instead. Variable codes are t2m (mean 2 m air temperature), t2m_max and t2m_min (daily extremes), td2m (dewpoint), u10 and v10 (wind components), sp (surface pressure) and tp (total precipitation).

**Example — Get daily temperature and rainfall for Montevideo**

1. Connect an LCZ map inside Latin America to LCZ map.
2. Set Years to 2023 and Months to 1,2.
3. In Variables, keep t2m and tp (add others if needed). Keep Resampling as average.
4. Choose the output path for ERA5 stack and click Run.

**What you get.** A multi-band GeoTIFF with one band per variable and day, named variable_date. Units are converted to °C, mm and hPa; wind stays in m/s. A study area outside the Latin American mirror stops with a clear message pointing to the global ERA5 tool.

**Key terms.**

- **ERA5-Land** — a ECMWF reanalysis of land-surface climate at about 9–11 km. LCZ4py offers daily data for Latin America and monthly means globally. Variable codes: t2m (2 m air temperature), t2m_max/t2m_min (daily extremes, Latin America only), td2m (2 m dewpoint), u10/v10 (10 m wind components), sp (surface pressure), tp (total precipitation).
- **Reanalysis** — a gridded climate record produced by running a weather model constrained by many observations. It fills gaps in space and time but is a model product, not a direct measurement at your station.
- **Resampling** — how data on a coarse grid are converted to the finer LCZ grid. Average is the default for continuous variables, bilinear smooths, and nearest keeps categorical codes unchanged.

**Related tools.** [ERA5-Land monthly on the LCZ grid (global, CDS API)](#lcz_grid_era5_global), [Statistics of a gridded stack per LCZ](#lcz_cal_indexes), [Plot LCZ vs. continuous variable](#plot_lcz_relationship)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_grid_era5.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/07_gridded_climate_environment.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/07_gridded_climate_environment.pt.ipynb) · [ERA5-Land daily aggregates for Latin America (Zenodo)](https://zenodo.org/doi/10.5281/zenodo.10013254) · [Copernicus — ERA5-Land](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land)

---

<a id="lcz_grid_era5_global"></a>

#### ERA5-Land monthly on the LCZ grid (global, CDS API)

`lcz_grid_era5_global()` · Group: 5 - Gridded climate and environment · `ERA5 stack` — raster, GeoTIFF.

Downloads global ERA5-Land monthly means through the Copernicus CDS API and aligns them to your LCZ grid.

**When to use it.** Use this for any region outside Latin America, or when monthly means are enough. It needs a free Copernicus CDS account and API key. Create a QGIS authentication configuration (Basic authentication, with your CDS key as the password) and select it in CDS credentials. Monthly means offer t2m, td2m, u10, v10, sp and tp, but not daily maximum/minimum temperature.

**Example — Get global monthly ERA5-Land for Berlin**

1. Create a QGIS authentication configuration containing your CDS API key as the password.
2. Connect the Berlin LCZ map to LCZ map and set Years to 2023.
3. Keep Variables as t2m and tp, and select your configuration in CDS credentials.
4. Choose the output path for ERA5 stack and click Run.

**What you get.** A multi-band GeoTIFF with one band per variable and month, named variable_date. Temperatures are in °C, precipitation in mm and pressure in hPa. Requests are queued by the CDS service, so the first run can take several minutes.

**Key terms.**

- **ERA5-Land** — a ECMWF reanalysis of land-surface climate at about 9–11 km. LCZ4py offers daily data for Latin America and monthly means globally. Variable codes: t2m (2 m air temperature), t2m_max/t2m_min (daily extremes, Latin America only), td2m (2 m dewpoint), u10/v10 (10 m wind components), sp (surface pressure), tp (total precipitation).
- **CDS API** — the free service used to download ERA5 data. It needs a free account and an API key from the CDS website.
- **Reanalysis** — a gridded climate record produced by running a weather model constrained by many observations. It fills gaps in space and time but is a model product, not a direct measurement at your station.
- **Resampling** — how data on a coarse grid are converted to the finer LCZ grid. Average is the default for continuous variables, bilinear smooths, and nearest keeps categorical codes unchanged.

**Related tools.** [ERA5-Land daily on the LCZ grid (Latin America)](#lcz_grid_era5), [Statistics of a gridded stack per LCZ](#lcz_cal_indexes), [Plot LCZ vs. continuous variable](#plot_lcz_relationship)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_grid_era5_global.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/07_gridded_climate_environment.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/07_gridded_climate_environment.pt.ipynb) · [Copernicus CDS — how to get an API key](https://cds.climate.copernicus.eu/how-to-api) · [ERA5-Land monthly means dataset](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land-monthly-means)

---

<a id="lcz_grid_pdsi"></a>

#### Drought index (PDSI) on the LCZ grid

`lcz_grid_pdsi()` · Group: 5 - Gridded climate and environment · `PDSI stack` — raster, GeoTIFF.

Downloads the monthly Palmer Drought Severity Index (PDSI) from TerraClimate and resamples it onto your LCZ grid.

**When to use it.** Use this to add drought context to an LCZ study. PDSI is precomputed upstream, so no calibration period is needed. Leave Years empty to use the last two complete years.

**Example — Get monthly PDSI for 2023**

1. Connect your LCZ map to LCZ map.
2. Set Years to 2023 and leave Months empty for all months.
3. Keep Resampling as average, choose the output path for PDSI stack and click Run.

**What you get.** A monthly multi-band GeoTIFF. Negative values mean drier than normal (about −2 to −4 is drought, below −4 extreme drought); positive values mean wet conditions. Use Statistics of a gridded stack per LCZ to compare classes.

**Key terms.**

- **PDSI** — a soil-moisture drought index. Negative values mean drier than normal; roughly −2 to −4 is drought and below −4 is extreme drought. Positive values mean wet conditions.
- **TerraClimate** — a monthly global climate and water-balance dataset at about 4 km resolution, produced by the Climatology Lab (Abatzoglou et al. 2018).
- **Resampling** — how data on a coarse grid are converted to the finer LCZ grid. Average is the default for continuous variables, bilinear smooths, and nearest keeps categorical codes unchanged.

**Related tools.** [Statistics of a gridded stack per LCZ](#lcz_cal_indexes), [SPI (Standardised Precipitation Index)](#lcz_climate_compute_spi), [SPEI (Standardised Precipitation-Evapotranspiration Index)](#lcz_climate_compute_spei)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_grid_pdsi.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/07_gridded_climate_environment.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/07_gridded_climate_environment.pt.ipynb) · [TerraClimate datasets](https://www.climatologylab.org/terraclimate.html) · [Abatzoglou et al. (2018), TerraClimate paper](https://doi.org/10.1038/sdata.2017.191)

---

<a id="lcz_grid_pollution_ghap"></a>

#### Air pollution (GHAP) on the LCZ grid

`lcz_grid_pollution_ghap()` · Group: 5 - Gridded climate and environment · `Pollution stack` — raster, GeoTIFF.

Downloads GHAP air-pollution layers (PM2.5, O3, CO) and aligns them to your LCZ grid.

**When to use it.** Use this for air-quality context without credentials. Choose Pollutants, Resolution and optional years/months. Note that O3 and CO are available only as annual data; PM2.5 also has monthly and daily products.

**Example — Get monthly PM2.5 for a summer**

1. Connect your LCZ map to LCZ map.
2. Set Pollutants to pm25, Resolution to monthly, Years to 2020 and Months to 6,7,8.
3. Choose the output path for Pollution stack and click Run.

**What you get.** A multi-band GeoTIFF with one band per pollutant and period, named pollutant_date. Use Statistics of a gridded stack per LCZ to see how pollution differs by LCZ class, or Plot LCZ vs. continuous variable for one band.

**Key terms.**

- **GHAP** — Global High Air Pollutants, a high-resolution global air-quality dataset distributed through Zenodo.
- **PM2.5** — fine particulate matter with a diameter of 2.5 micrometres or less, in micrograms per cubic metre (µg/m³).
- **LCZ map** — a GeoTIFF whose pixel values are LCZ class codes 1–17. Value 0 means no data. LCZ4QGIS writes it with the official LCZ colour table.

**Related tools.** [Air pollution (MERRA-2) on the LCZ grid](#lcz_grid_pollution_merra2), [Statistics of a gridded stack per LCZ](#lcz_cal_indexes), [Plot LCZ vs. continuous variable](#plot_lcz_relationship)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_grid_pollution_ghap.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/07_gridded_climate_environment.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/07_gridded_climate_environment.pt.ipynb) · [GHAP dataset (Zenodo)](https://doi.org/10.5281/zenodo.10800980) · [Anjos et al. (2025), LCZ4r / LCZ4py workflow paper](https://www.nature.com/articles/s41598-025-92000-0)

---

<a id="lcz_grid_pollution_merra2"></a>

#### Air pollution (MERRA-2) on the LCZ grid

`lcz_grid_pollution_merra2()` · Group: 5 - Gridded climate and environment · `Pollution stack` — raster, GeoTIFF.

Downloads NASA MERRA-2 aerosol layers (PM2.5, AOD, SO2) and aligns them to your LCZ grid.

**When to use it.** Use this when you need MERRA-2 aerosols or AOD. It requires a free NASA Earthdata Login. In QGIS, create a Basic authentication configuration with your Earthdata username and password, then select it in Earthdata credentials. SO2 is monthly only.

**Example — Get monthly PM2.5 and AOD for 2023**

1. Create a QGIS authentication configuration with your Earthdata username and password.
2. Connect your LCZ map, set Pollutants to pm25 and aod, Resolution to monthly and Years to 2023.
3. Select your configuration in Earthdata credentials, choose the output path for Pollution stack and click Run.

**What you get.** A multi-band GeoTIFF with one band per pollutant and period, named pollutant_date. PM2.5 is derived from MERRA-2 aerosol species and expressed in µg/m³; AOD is unitless.

**Key terms.**

- **MERRA-2** — NASA's Modern-Era Retrospective analysis for Research and Applications, Version 2, a global reanalysis that includes aerosol fields.
- **AOD** — a unitless measure of how much sunlight aerosols absorb or scatter in the atmosphere. Higher values mean more haze or smoke.
- **PM2.5** — fine particulate matter with a diameter of 2.5 micrometres or less, in micrograms per cubic metre (µg/m³).
- **Earthdata Login** — NASA's free single sign-on account, required for MERRA-2 downloads.

**Related tools.** [Air pollution (GHAP) on the LCZ grid](#lcz_grid_pollution_ghap), [Statistics of a gridded stack per LCZ](#lcz_cal_indexes), [Plot LCZ vs. continuous variable](#plot_lcz_relationship)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_grid_pollution_merra2.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/07_gridded_climate_environment.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/07_gridded_climate_environment.pt.ipynb) · [NASA MERRA-2 project](https://gmao.gsfc.nasa.gov/reanalysis/MERRA-2/) · [NASA Earthdata Login](https://urs.earthdata.nasa.gov/)

---

<a id="lcz_cal_indexes"></a>

#### Statistics of a gridded stack per LCZ

`lcz_cal_indexes()` · Group: 5 - Gridded climate and environment · `Table (CSV)` — table, CSV; `Figure (PNG)` — figure, PNG.

Summarises any band of an LCZ-aligned gridded stack (rainfall, ERA5, PDSI, pollution or LST) by LCZ class.

**When to use it.** Use this after any gridded download tool to compute zonal statistics for each LCZ class. The stack must be the GeoTIFF produced by that tool, on the same grid as the LCZ map. Leave Band empty to pool all bands, or give a band name or its 1-based number.

**Example — Summarise monthly CHIRPS rainfall by LCZ**

1. Connect your LCZ map and the CHIRPS GeoTIFF to Gridded stack.
2. Leave Band empty to pool all months, or enter 1 for the first month.
3. Set Variable label to Rainfall and Units to mm.
4. Choose output paths for Table (CSV) and Figure (PNG), then click Run.

**What you get.** A table with one row per LCZ class (pixel count, mean, standard deviation, minimum, maximum, median) and a chart of class means. Use Band to avoid mixing dates or variables in the same summary.

**Key terms.**

- **Zonal statistics** — summary statistics (mean, median, minimum, maximum, spread) of raster values calculated inside each class or zone, here each LCZ class or each station neighbourhood.
- **CHIRPS** — Climate Hazards Group InfraRed Precipitation with Station data, a quasi-global rainfall dataset at about 5.5 km resolution.
- **ERA5-Land** — a ECMWF reanalysis of land-surface climate at about 9–11 km. LCZ4py offers daily data for Latin America and monthly means globally. Variable codes: t2m (2 m air temperature), t2m_max/t2m_min (daily extremes, Latin America only), td2m (2 m dewpoint), u10/v10 (10 m wind components), sp (surface pressure), tp (total precipitation).
- **PDSI** — a soil-moisture drought index. Negative values mean drier than normal; roughly −2 to −4 is drought and below −4 is extreme drought. Positive values mean wet conditions.
- **Resampling** — how data on a coarse grid are converted to the finer LCZ grid. Average is the default for continuous variables, bilinear smooths, and nearest keeps categorical codes unchanged.

**Related tools.** [Statistics of spectral indices per LCZ](#lcz_cal_indices), [Plot LCZ vs. continuous variable](#plot_lcz_relationship), [CHIRPS rainfall on the LCZ grid](#lcz_grid_chirps)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/general/lcz_cal_indexes.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/07_gridded_climate_environment.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/general/07_gridded_climate_environment.pt.ipynb) · [CHIRPS rainfall data (UC Santa Barbara)](https://www.chc.ucsb.edu/data/chirps) · [Anjos et al. (2025), LCZ4r / LCZ4py workflow paper](https://www.nature.com/articles/s41598-025-92000-0)

---

### 6 - Time series and anomalies (3 tools)

<a id="lcz_ts"></a>

#### LCZ time series

`lcz_ts()` · Group: 6 - Time series and anomalies · `Figure (PNG)` — figure, PNG; `Table (CSV)` — table, CSV (optional).

Plots a time series of station observations, such as air temperature, averaged and compared by LCZ class.

**When to use it.** Use this with an LCZ map and station observations. Each station is assigned to the LCZ class at its location. Choose an averaging frequency (hour to year) and optionally split the chart by season, month or time of day.

**Example — Hourly air temperature by LCZ in Berlin**

1. Connect the LCZ map to LCZ map and the Berlin stations point layer to Station observations.
2. Choose the Date/time field, Variable field, and Station id field.
3. Set Time frequency to hour and Chart type to basic_line. Optionally set Split by to month.
4. Set output paths for Figure (PNG) and the optional Table (CSV), then click Run.

**What you get.** One curve per LCZ class (or a heatmap) of the averaged variable, plus an optional table. Stations outside valid LCZ classes 1–17 are excluded. Use the advanced year, month and date filters to narrow the period.

**Key terms.**

- **Station data** — a point layer or table of observations. Each row needs a date/time, the measured value, a station ID and coordinates (point geometry, or latitude and longitude fields).
- **LCZ** — a land-cover and urban-form class from the Stewart & Oke (2012) scheme. Built types are LCZ 1–10; natural cover types are LCZ 11–17 (also written A–G).
- **Air temperature** — the temperature measured by weather stations about 2 m above the ground. It is different from satellite land surface temperature.

**Related tools.** [Temperature anomalies per LCZ](#lcz_anomaly), [Air UHI intensity](#lcz_uhi_intensity), [Diurnal temperature range](#lcz_dtr)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/local/lcz_ts.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/01_lcz_time_series.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/01_lcz_time_series.pt.ipynb) · [Example station dataset — Berlin (CSV)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/lcz_data_berlin.csv)

---

<a id="lcz_anomaly"></a>

#### Temperature anomalies per LCZ

`lcz_anomaly()` · Group: 6 - Time series and anomalies · `Figure (PNG)` — figure, PNG; `Table (CSV)` — table, CSV (optional).

Shows how much each station, and its LCZ class, is warmer or cooler than the network average.

**When to use it.** Use this to compare stations or LCZ classes against the mean of all stations for the chosen period. Positive anomalies are warmer than the network mean, negative anomalies are cooler.

**Example — Which LCZ classes are warmest in Berlin?**

1. Connect the LCZ map and the Berlin stations layer, and choose the Date/time, Variable and Station id fields.
2. Keep Chart type as diverging_bar (or choose bar, dot, lollipop or scatter).
3. Leave Split by empty for one chart, or choose season or month for faceted charts.
4. Set the figure and optional table paths, then click Run.

**What you get.** A chart ordered by anomaly, with warm anomalies on one side of zero and cool anomalies on the other, plus an optional table with station, LCZ, mean value, reference value, anomaly and sample count. The reference is the network mean for each time step.

**Key terms.**

- **Anomaly** — the difference between a value and a reference. Here, a station's mean temperature minus the network mean: positive is warmer than average, negative is cooler.
- **Station data** — a point layer or table of observations. Each row needs a date/time, the measured value, a station ID and coordinates (point geometry, or latitude and longitude fields).
- **Air temperature** — the temperature measured by weather stations about 2 m above the ground. It is different from satellite land surface temperature.

**Related tools.** [LCZ time series](#lcz_ts), [Anomaly map (interpolated)](#lcz_anomaly_map), [Air UHI intensity](#lcz_uhi_intensity)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/local/lcz_anomaly.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/02_temperature_anomalies.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/02_temperature_anomalies.pt.ipynb) · [Example station dataset — Berlin (CSV)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/lcz_data_berlin.csv)

---

<a id="lcz_anomaly_map"></a>

#### Anomaly map (interpolated)

`lcz_anomaly_map()` · Group: 6 - Time series and anomalies · `Anomaly raster` — raster, GeoTIFF.

Interpolates station anomalies relative to the network mean into a raster aligned to the LCZ map.

**When to use it.** Use this to turn station anomalies into a continuous map. You need at least two stations sharing each time step. Kriging is the default; LCZ as drift (external drift kriging) uses the LCZ class pattern as a trend when at least two LCZ classes are present.

**Example — Map temperature anomalies across Berlin**

1. Connect the LCZ map and Berlin stations, and choose the Date/time, Variable and Station id fields.
2. Set Spatial resolution (m) to 100 and Temporal resolution to hour (or day).
3. Keep Method as krige, Variogram model as Sph and Use LCZ as drift ticked.
4. Choose the output path for Anomaly raster and click Run.

**What you get.** A multi-band GeoTIFF with one band per time step (or one band per group when Split by is set). Each band is the interpolated anomaly: station value minus the network mean for that time step.

**Key terms.**

- **Anomaly** — the difference between a value and a reference. Here, a station's mean temperature minus the network mean: positive is warmer than average, negative is cooler.
- **Kriging** — a geostatistical interpolation method that uses a variogram to weight nearby stations by spatial correlation. Ordinary kriging estimates the local mean from the stations; external-drift kriging adds LCZ class as a trend.
- **External Drift Kriging** — kriging that uses an auxiliary map (here, LCZ class) as a large-scale trend, while station data correct the local values. It can work well when stations are sparse but LCZ explains part of the pattern.
- **Variogram** — a plot and model of how quickly values become less similar as the distance between stations increases. The fitted model (Spherical, Exponential, Gaussian or Stable) feeds kriging weights.
- **Station data** — a point layer or table of observations. Each row needs a date/time, the measured value, a station ID and coordinates (point geometry, or latitude and longitude fields).

**Related tools.** [Temperature anomalies per LCZ](#lcz_anomaly), [Plot interpolated map](#lcz_plot_interp), [Variogram](#lcz_variogram)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/local/lcz_anomaly_map.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/02_temperature_anomalies.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/02_temperature_anomalies.pt.ipynb) · [Example station dataset — Berlin (CSV)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/lcz_data_berlin.csv)

---

### 7 - Urban heat island (2 tools)

<a id="lcz_uhi_intensity"></a>

#### Air UHI intensity

`lcz_uhi_intensity()` · Group: 7 - Urban heat island · `Figure (PNG)` — figure, PNG; `Table (CSV)` — table, CSV (optional).

Calculates air Urban Heat Island (UHI) intensity from station data: mean urban temperature minus mean rural temperature.

**When to use it.** Use this with station air temperature and an LCZ map. With Method LCZ, built classes 1–10 are urban and natural classes 11–16 are rural (water, class 17, is excluded). With Method manual, list urban and rural station IDs yourself.

**Example — Hourly air UHI intensity in Berlin**

1. Connect the LCZ map and Berlin stations, and choose the Date/time, Variable and Station id fields.
2. Set Time frequency to hour, Urban/rural definition to LCZ (built LCZ 1–10 = urban, natural LCZ 11–16 = rural), and Split by to month if you want one panel per month.
3. Optionally tick Group urban/rural in one panel to show urban, rural and UHI together.
4. Set the figure and optional table paths, then click Run.

**What you get.** A UHI time series (urban minus rural, in °C) with an optional table of urban mean, rural mean and UHI. Time steps where either the urban or rural side has no valid observation are dropped, so a missing rural reference never becomes a false zero. For satellite surface temperature, use Surface UHI (LST-based) instead.

**Key terms.**

- **UHI** — the warmth of an urban area relative to its rural surroundings. Air UHI uses station air temperature; surface UHI uses satellite LST.
- **Air temperature** — the temperature measured by weather stations about 2 m above the ground. It is different from satellite land surface temperature.
- **Station data** — a point layer or table of observations. Each row needs a date/time, the measured value, a station ID and coordinates (point geometry, or latitude and longitude fields).
- **LCZ** — a land-cover and urban-form class from the Stewart & Oke (2012) scheme. Built types are LCZ 1–10; natural cover types are LCZ 11–17 (also written A–G).

**Related tools.** [Surface UHI (LST-based)](#lcz_uhi_surface), [Temperature anomalies per LCZ](#lcz_anomaly), [LCZ time series](#lcz_ts)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/local/lcz_uhi_intensity.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/03_urban_heat_island.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/03_urban_heat_island.pt.ipynb) · [Example station dataset — Berlin (CSV)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/lcz_data_berlin.csv) · [Anjos et al. (2025), LCZ4r / LCZ4py workflow paper](https://www.nature.com/articles/s41598-025-92000-0)

---

<a id="lcz_uhi_surface"></a>

#### Surface UHI (LST-based)

`lcz_uhi_surface()` · Group: 7 - Urban heat island · `Table (CSV)` — table, CSV (optional); `Figure (PNG)` — figure, PNG; `SUHI raster` — raster, GeoTIFF (optional).

Calculates Surface Urban Heat Island (SUHI) metrics from an LST stack and LCZ map, from simple urban–rural differences to hotspots and persistence.

**When to use it.** Use this after Get land surface temperature. Choose one method per run for a single clear result. Urban_rural compares urban and rural mean LST; percentile uses a low rural percentile as baseline; lcz compares each class with the reference LCZ; utfvi maps thermal comfort classes; hotspot finds significant hot/cold clusters; transect builds an urban–rural gradient; persistence maps how often each pixel is hotter than the rural baseline.

**Example — Compare each LCZ class with low plants**

1. Connect the LCZ map and the LST stack (same grid) to LCZ map and LST stack.
2. Set Method to lcz and keep Reference LCZ at 14 (low plants), or change it to match your rural class.
3. Choose a Figure style and output paths for Table (CSV) and Figure (PNG). For spatial methods you can also set SUHI raster.
4. Click Run.

**What you get.** A figure and table for the chosen method (for example mean ΔT per LCZ against the reference class), and a raster for spatial methods such as percentile, hotspot, transect or persistence. SUHI measures surface temperature, not air temperature; interpret it alongside, not instead of, station-based UHI.

**Key terms.**

- **SUHI** — the urban–rural temperature contrast measured from satellite land surface temperature. It is a different quantity from the canopy-layer UHI measured with station air temperature.
- **LST** — the temperature of the ground, roofs or water surface measured by a satellite, in °C or K. It is not the same as the air temperature measured at 2 m by a weather station.
- **UTFVI** — (LST − mean LST) / mean LST, calculated in Kelvin and grouped into thermal comfort classes. It is used to map the urban thermal environment.
- **Hotspot (Getis-Ord Gi*)** — a local spatial statistic that flags clusters of unusually high values (hot spots) or low values (cold spots) compared with their neighbours, at a chosen confidence level.
- **Reference LCZ** — the class used as the rural baseline in a comparison. LCZ 14 (low plants) is the LCZ4py default; confirm it matches your study area.

**Related tools.** [Get land surface temperature (GOES / Sentinel-3 / Landsat)](#lcz_get_lst), [Plot LCZ map](#lcz_plot_map), [Air UHI intensity](#lcz_uhi_intensity)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/local/lcz_uhi_surface.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/03_urban_heat_island.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/03_urban_heat_island.pt.ipynb) · [Voogt & Oke (2003), thermal remote sensing of urban climates](<https://doi.org/10.1016/S0034-4257(03)00079-8>) · [Anjos et al. (2025), LCZ4r / LCZ4py workflow paper](https://www.nature.com/articles/s41598-025-92000-0)

---

### 8 - Interpolation and geostatistics (6 tools)

<a id="lcz_interp_map"></a>

#### Interpolate air temperature (kriging / RBF / IDW)

`lcz_interp_map()` · Group: 8 - Interpolation and geostatistics · `Interpolated raster` — raster, GeoTIFF.

Interpolates station air temperature or another variable onto a regular grid aligned to the LCZ map using kriging, RBF or IDW.

**When to use it.** Use this when you need a continuous surface from station observations. Kriging with LCZ as drift is the LCZ-informed default. RBF and IDW are faster alternatives that ignore LCZ. Check quality first with Evaluate interpolation.

**Example — Kriging interpolation of Berlin air temperature**

1. Connect the LCZ map and Berlin stations, and choose the Date/time, Variable and Station id fields.
2. Set Spatial resolution (m) to 100 and Temporal resolution to hour.
3. Keep Method as krige, Variogram model as Sph and Use LCZ as drift ticked.
4. Choose the output path for Interpolated raster and click Run.

**What you get.** A multi-band GeoTIFF aligned to the LCZ grid, one band per time step (or per group when Split by is set). For kriging with drift, at least two distinct LCZ classes must be present among the stations; otherwise ordinary kriging is used.

**Key terms.**

- **Kriging** — a geostatistical interpolation method that uses a variogram to weight nearby stations by spatial correlation. Ordinary kriging estimates the local mean from the stations; external-drift kriging adds LCZ class as a trend.
- **External Drift Kriging** — kriging that uses an auxiliary map (here, LCZ class) as a large-scale trend, while station data correct the local values. It can work well when stations are sparse but LCZ explains part of the pattern.
- **RBF** — fits a smooth mathematical surface through the station values. It needs no variogram and works well with roughly 10–200 stations.
- **IDW** — interpolation that gives each station a weight proportional to the inverse of its distance to the prediction point. It is fast and deterministic but does not model spatial correlation.
- **Station data** — a point layer or table of observations. Each row needs a date/time, the measured value, a station ID and coordinates (point geometry, or latitude and longitude fields).

**Related tools.** [Evaluate interpolation (LOOCV / hold-out)](#lcz_interp_eval), [Variogram](#lcz_variogram), [Plot interpolated map](#lcz_plot_interp)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/local/lcz_interp_map.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/04_spatial_interpolation_geostats.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/04_spatial_interpolation_geostats.pt.ipynb) · [Example station dataset — Berlin (CSV)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/lcz_data_berlin.csv) · [Anjos et al. (2025), LCZ4r / LCZ4py workflow paper](https://www.nature.com/articles/s41598-025-92000-0)

---

<a id="lcz_interp_map_plus"></a>

#### Interpolate with machine learning + UCP

`lcz_interp_map_plus()` · Group: 8 - Interpolation and geostatistics · `Interpolated raster` — raster, GeoTIFF; `Uncertainty raster` — raster, GeoTIFF (optional); `Feature importance (CSV)` — table, CSV (optional).

Predicts a temperature surface from station data and Urban Canopy Parameters using Random Forest or linear regression (OLS), which suits areas with few stations.

**When to use it.** Use this when station density is low and LCZ/UCP predictors can supply spatial detail. Choose Random Forest for non-linear relationships, or OLS for a fast, interpretable linear model. The first run downloads UCP layers and may take time.

**Example — Random Forest interpolation with UCP for Berlin**

1. Connect the LCZ map and Berlin stations, and choose the Date/time, Variable and Station id fields.
2. Keep Model as rf, Spatial resolution (m) at 100 and Temporal resolution at hour.
3. Set Trees (rf) to 200; leave PCA and Add LCZ parameters as predictors off unless you need them.
4. Set the output for Interpolated raster and optionally Uncertainty raster and Feature importance (CSV), then click Run.

**What you get.** A predicted GeoTIFF on the LCZ grid, an optional uncertainty raster (the spread of Random Forest tree predictions) and an optional CSV ranking predictor importance. The model is validated separately with Evaluate ML interpolation.

**Key terms.**

- **Random Forest** — an ensemble of decision trees. It captures non-linear relationships, resists outliers and can rank which predictors matter most; the spread of its trees gives a prediction uncertainty.
- **OLS** — a linear regression model. It is fast and easy to interpret, but it can only capture linear relationships between predictors and the target.
- **UCP** — measurable descriptors of urban form and cover, such as building height and fraction, vegetation cover and surface roughness. They help explain why LCZ classes behave differently.
- **PCA** — a technique that replaces many correlated predictors with a smaller number of uncorrelated components.
- **Station data** — a point layer or table of observations. Each row needs a date/time, the measured value, a station ID and coordinates (point geometry, or latitude and longitude fields).

**Related tools.** [Evaluate ML interpolation](#lcz_interp_eval_plus), [Get Urban Canopy Parameters (GHSL, WUMPOD, vegetation)](#lcz_get_ucp), [Plot interpolated map](#lcz_plot_interp)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/local/lcz_interp_map_plus.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/05_ml_interpolation_ucp.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/05_ml_interpolation_ucp.pt.ipynb) · [Example station dataset — Berlin (CSV)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/lcz_data_berlin.csv) · [scikit-learn — Random Forest user guide](https://scikit-learn.org/stable/modules/ensemble.html#forest)

---

<a id="lcz_interp_eval"></a>

#### Evaluate interpolation (LOOCV / hold-out)

`lcz_interp_eval()` · Group: 8 - Interpolation and geostatistics · `Table (CSV)` — table, CSV.

Estimates how accurately kriging, RBF or IDW interpolation predicts station values, using leave-one-out or hold-out cross-validation.

**When to use it.** Use this before trusting an interpolated map, or to compare methods. Leave One-out cross-validation is on by default; untick it to use a random hold-out split controlled by Train ratio.

**Example — Validate kriging against Berlin stations**

1. Connect the LCZ map and Berlin stations, and choose the Date/time, Variable and Station id fields.
2. Keep Leave-one-out cross-validation ticked, Temporal resolution as hour, and Variogram model as Sph.
3. Keep Use LCZ as drift ticked and set the output path for Table (CSV).
4. Click Run.

**What you get.** A CSV table with one row per station and time step: observed, predicted, residual, RMSE and MAE. Summarise RMSE and MAE by time or station to see where the interpolation struggles; lower values mean better accuracy in the variable's units.

**Key terms.**

- **LOOCV** — each station is predicted from all remaining stations in turn. The differences between observed and predicted values estimate the interpolation error.
- **RMSE** — a typical prediction error in the variable's units. It penalises large errors more than MAE; lower is better.
- **MAE** — the average size of prediction errors, in the same units as the variable. Lower is better.
- **Kriging** — a geostatistical interpolation method that uses a variogram to weight nearby stations by spatial correlation. Ordinary kriging estimates the local mean from the stations; external-drift kriging adds LCZ class as a trend.
- **Station data** — a point layer or table of observations. Each row needs a date/time, the measured value, a station ID and coordinates (point geometry, or latitude and longitude fields).

**Related tools.** [Interpolate air temperature (kriging / RBF / IDW)](#lcz_interp_map), [Evaluate ML interpolation](#lcz_interp_eval_plus), [Variogram](#lcz_variogram)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/local/lcz_interp_eval.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/04_spatial_interpolation_geostats.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/04_spatial_interpolation_geostats.pt.ipynb) · [Example station dataset — Berlin (CSV)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/lcz_data_berlin.csv)

---

<a id="lcz_interp_eval_plus"></a>

#### Evaluate ML interpolation

`lcz_interp_eval_plus()` · Group: 8 - Interpolation and geostatistics · `Table (CSV)` — table, CSV.

Cross-validates the machine-learning interpolation (Random Forest or OLS with UCP) and reports per-station accuracy.

**When to use it.** Use this to check whether the extra predictors in Interpolate with machine learning + UCP actually improve predictions. Keep Leave One-out cross-validation ticked, or untick it for a hold-out split.

**Example — Validate Random Forest interpolation for Berlin**

1. Connect the LCZ map and Berlin stations, and choose the Date/time, Variable and Station id fields.
2. Keep Model as rf, Leave-one-out cross-validation ticked and Trees (rf) at 200.
3. Set Temporal resolution to hour and choose the output path for Table (CSV).
4. Click Run.

**What you get.** A CSV table with observed, predicted, residual, RMSE, MAE and R² for each station and group. Compare it with the kriging evaluation on the same period; the model with lower RMSE and higher R² is not automatically better everywhere, so also inspect residuals spatially.

**Key terms.**

- **Random Forest** — an ensemble of decision trees. It captures non-linear relationships, resists outliers and can rank which predictors matter most; the spread of its trees gives a prediction uncertainty.
- **OLS** — a linear regression model. It is fast and easy to interpret, but it can only capture linear relationships between predictors and the target.
- **LOOCV** — each station is predicted from all remaining stations in turn. The differences between observed and predicted values estimate the interpolation error.
- **RMSE** — a typical prediction error in the variable's units. It penalises large errors more than MAE; lower is better.
- **MAE** — the average size of prediction errors, in the same units as the variable. Lower is better.

**Related tools.** [Interpolate with machine learning + UCP](#lcz_interp_map_plus), [Evaluate interpolation (LOOCV / hold-out)](#lcz_interp_eval), [Get Urban Canopy Parameters (GHSL, WUMPOD, vegetation)](#lcz_get_ucp)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/local/lcz_interp_map_plus.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/05_ml_interpolation_ucp.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/05_ml_interpolation_ucp.pt.ipynb) · [Example station dataset — Berlin (CSV)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/lcz_data_berlin.csv)

---

<a id="lcz_variogram"></a>

#### Variogram

`lcz_variogram()` · Group: 8 - Interpolation and geostatistics · `Table (CSV)` — table, CSV; `Figure (PNG)` — figure, PNG.

Computes an empirical semivariogram of station data and fits a theoretical model that describes how similarity decays with distance.

**When to use it.** Use this before kriging to understand spatial correlation and choose a variogram model. It uses station coordinates, so a spatial resolution value is not needed for the calculation. Choose Sph, Exp, Gau or Ste.

**Example — Explore spatial correlation of Berlin temperature**

1. Connect the LCZ map and Berlin stations, and choose the Date/time, Variable and Station id fields.
2. Keep Model as Sph and Lags at 20; leave Max distance at 0 to use the 90th percentile of station distances.
3. Set the output paths for Table (CSV) and Figure (PNG), then click Run.

**What you get.** A CSV table of empirical semivariance by distance lag and a figure with the fitted model. A short range means nearby stations are similar only over short distances; a long range supports interpolating across a wider gap.

**Key terms.**

- **Variogram** — a plot and model of how quickly values become less similar as the distance between stations increases. The fitted model (Spherical, Exponential, Gaussian or Stable) feeds kriging weights.
- **Kriging** — a geostatistical interpolation method that uses a variogram to weight nearby stations by spatial correlation. Ordinary kriging estimates the local mean from the stations; external-drift kriging adds LCZ class as a trend.
- **Station data** — a point layer or table of observations. Each row needs a date/time, the measured value, a station ID and coordinates (point geometry, or latitude and longitude fields).

**Related tools.** [Interpolate air temperature (kriging / RBF / IDW)](#lcz_interp_map), [Evaluate interpolation (LOOCV / hold-out)](#lcz_interp_eval), [Plot interpolated map](#lcz_plot_interp)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/local/lcz_variogram.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/04_spatial_interpolation_geostats.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/04_spatial_interpolation_geostats.pt.ipynb) · [Example station dataset — Berlin (CSV)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/lcz_data_berlin.csv)

---

<a id="lcz_plot_interp"></a>

#### Plot interpolated map

`lcz_plot_interp()` · Group: 8 - Interpolation and geostatistics · `Figure (PNG)` — figure, PNG.

Creates a cartographic figure of an interpolated raster, with units, a colour palette, legend, scale bar and north arrow.

**When to use it.** Use this after Interpolate air temperature or Interpolate with machine learning + UCP to turn the GeoTIFF into a clean map for a report. Choose a colour-vision-deficiency-safe palette that matches the variable.

**Example — Map interpolated air temperature**

1. Connect the interpolated GeoTIFF to Interpolated raster.
2. Set Palette to muted (good for temperature), enter Units such as °C, and set Title and caption if needed.
3. Tick Facet bands to show every time step as a small multiple, or leave it off to map the selected band.
4. Choose the output path for Figure (PNG) and click Run.

**What you get.** A map figure with a legend or colour bar, scale bar and north arrow. Scale bar and north arrow are skipped for geographic CRS or if no georeferencing is available; the map itself is still drawn.

**Key terms.**

- **Colour-blind palette** — an alternative set of LCZ colours designed to stay distinguishable with red–green colour-vision deficiency. It preserves the same class order as the standard palette.
- **CRS** — the rules that connect raster or vector coordinates to locations on the Earth. Output grids inherit the LCZ map's CRS unless stated otherwise.
- **Kriging** — a geostatistical interpolation method that uses a variogram to weight nearby stations by spatial correlation. Ordinary kriging estimates the local mean from the stations; external-drift kriging adds LCZ class as a trend.

**Related tools.** [Interpolate air temperature (kriging / RBF / IDW)](#lcz_interp_map), [Interpolate with machine learning + UCP](#lcz_interp_map_plus), [Plot LCZ map](#lcz_plot_map)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/local/lcz_plot_interp.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/04_spatial_interpolation_geostats.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/04_spatial_interpolation_geostats.pt.ipynb) · [Example station dataset — Berlin (CSV)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/lcz_data_berlin.csv)

---

### 9 - Climate metrics and comfort (4 tools)

<a id="lcz_dtr"></a>

#### Diurnal temperature range

`lcz_dtr()` · Group: 9 - Climate metrics and comfort · `Table (CSV)` — table, CSV; `Figure (PNG)` — figure, PNG.

Computes the Diurnal Temperature Range (DTR = daily maximum minus daily minimum) at each station and compares it across LCZ classes.

**When to use it.** Use this with sub-daily air temperature (for example hourly) so that each day has a maximum and a minimum. With fewer observations per day, DTR may be underestimated. Leave Split by empty for one distribution, or use season or month.

**Example — Daily DTR by LCZ in Berlin**

1. Connect the LCZ map and Berlin stations, and choose the Date/time, Variable and Station id fields.
2. Keep Temporal resolution as day and Split by empty (or set season).
3. Choose a Figure style and output paths for Table (CSV) and Figure (PNG), then click Run.

**What you get.** A CSV table with one row per station per day and a box plot of DTR values grouped by LCZ class. Built LCZ 1–10 and natural LCZ 11–17 are distinguished in the chart. Higher DTR means a larger day–night swing.

**Key terms.**

- **DTR** — the difference between the daily maximum and daily minimum air temperature (Tmax − Tmin), in °C.
- **Station data** — a point layer or table of observations. Each row needs a date/time, the measured value, a station ID and coordinates (point geometry, or latitude and longitude fields).
- **Air temperature** — the temperature measured by weather stations about 2 m above the ground. It is different from satellite land surface temperature.
- **LCZ** — a land-cover and urban-form class from the Stewart & Oke (2012) scheme. Built types are LCZ 1–10; natural cover types are LCZ 11–17 (also written A–G).

**Related tools.** [LCZ time series](#lcz_ts), [Degree hours (heating / cooling)](#lcz_degree_hours), [Air UHI intensity](#lcz_uhi_intensity)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/local/lcz_temporal.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/06_temporal_climate_metrics.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/06_temporal_climate_metrics.pt.ipynb) · [Example station dataset — Berlin (CSV)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/lcz_data_berlin.csv)

---

<a id="lcz_degree_hours"></a>

#### Degree hours (heating / cooling)

`lcz_degree_hours()` · Group: 9 - Climate metrics and comfort · `Table (CSV)` — table, CSV; `Totals (CSV)` — table, CSV (optional); `Figure (PNG)` — figure, PNG.

Accumulates cooling or heating degree-hours per station and LCZ class relative to a comfort base temperature (default 18 °C).

**When to use it.** Use this to measure heat exposure (cooling) or cold exposure (heating) in different LCZ classes. The calculation assumes hourly observations; with a different interval each row counts as one step, so check the sample count column. Set Base temperature and Type (cooling or heating).

**Example — Cooling degree-hours by LCZ in Berlin**

1. Connect the LCZ map and Berlin stations, and choose the Date/time, Variable and Station id fields.
2. Keep Base temperature at 18 and Type as cooling (choose heating for HDH).
3. Optionally set Split by to season and choose output paths for Table (CSV), optional Totals (CSV) and Figure (PNG).
4. Click Run.

**What you get.** A table per station and period, optional total degree-hours, and a figure comparing LCZ classes. Cooling degree-hours rise when T is above the base; heating degree-hours rise when T is below it.

**Key terms.**

- **Degree hours** — accumulated temperature above (cooling) or below (heating) a base temperature, in °C·h. With hourly data, CDH = sum of max(0, T − base) and HDH = sum of max(0, base − T).
- **Station data** — a point layer or table of observations. Each row needs a date/time, the measured value, a station ID and coordinates (point geometry, or latitude and longitude fields).
- **Air temperature** — the temperature measured by weather stations about 2 m above the ground. It is different from satellite land surface temperature.

**Related tools.** [Diurnal temperature range](#lcz_dtr), [Thermal comfort (UTCI)](#lcz_utci), [LCZ time series](#lcz_ts)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/local/lcz_temporal.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/06_temporal_climate_metrics.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/06_temporal_climate_metrics.pt.ipynb) · [Example station dataset — Berlin (CSV)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/lcz_data_berlin.csv)

---

<a id="lcz_utci"></a>

#### Thermal comfort (UTCI)

`lcz_utci()` · Group: 9 - Climate metrics and comfort · `UTCI raster (needs a raster input)` — raster, GeoTIFF (optional); `Figure (PNG)` — figure, PNG.

Calculates the Universal Thermal Climate Index (UTCI) from air temperature, wind speed, relative humidity and mean radiant temperature.

**When to use it.** Use this to compare outdoor thermal comfort between LCZ classes. Each required input can be a raster or a constant value. Wind speed is at 10 m in m/s and relative humidity in %. If Mean radiant temperature is left empty, it is estimated from the LCZ sky view factor when an LCZ map is supplied, otherwise it is assumed equal to air temperature. This is a simplified screening approximation, not a certified UTCI assessment.

**Example — Thermal comfort map for a summer afternoon**

1. Connect an air-temperature raster to Air temperature (C) and a wind raster to Wind speed (m/s); enter constants for Relative humidity (%), for example 60.
2. Leave Mean radiant temperature empty and optionally connect the LCZ map; it helps estimate radiant temperature from sky view factor.
3. Set Output to index for a continuous UTCI map, or category for stress classes. Choose a Figure style and output paths.
4. Click Run.

**What you get.** A UTCI raster (only when at least one raster input is supplied) and a figure. Values are equivalent temperatures in °C; categories run from cold stress through no thermal stress to heat stress. Use it to compare scenarios or LCZ classes, not as a substitute for a full UTCI operational calculation.

**Key terms.**

- **UTCI** — an equivalent temperature (°C) that combines air temperature, wind speed, humidity and mean radiant temperature to describe human thermal stress.
- **SVF** — the fraction of the sky hemisphere visible from a point at ground level. 0 means the sky is fully blocked by buildings or trees; 1 means open sky.
- **Mean radiant temperature** — the uniform surface temperature that would give a person the same radiant heat load as the actual surroundings (sun, sky, buildings), in °C.
- **Air temperature** — the temperature measured by weather stations about 2 m above the ground. It is different from satellite land surface temperature.

**Related tools.** [Degree hours (heating / cooling)](#lcz_degree_hours), [Anthropogenic heat flux](#lcz_anthropogenic_heat), [Air UHI intensity](#lcz_uhi_intensity)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/local/lcz_thermal.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/07_thermal_comfort_anthropogenic_heat.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/07_thermal_comfort_anthropogenic_heat.pt.ipynb) · [UTCI — Universal Thermal Climate Index](https://www.utci.org/) · [Anjos et al. (2025), LCZ4r / LCZ4py workflow paper](https://www.nature.com/articles/s41598-025-92000-0)

---

<a id="lcz_anthropogenic_heat"></a>

#### Anthropogenic heat flux

`lcz_anthropogenic_heat()` · Group: 9 - Climate metrics and comfort · `Heat flux raster` — raster, GeoTIFF; `Figure (PNG)` — figure, PNG.

Estimates anthropogenic heat flux (QF, W/m²) per pixel from LCZ classes, using class-based literature values or an energy-balance estimate.

**When to use it.** Use this to map human heat emissions from an LCZ map without energy-consumption data. The simple method uses literature-derived ranges per LCZ class (their midpoints). The detailed method combines LCZ morphology — building surface fraction (BSF), impervious surface fraction (ISF) and height of roughness elements (HRE) — in an energy-balance estimate.

**Example — Estimate anthropogenic heat for Berlin**

1. Connect your LCZ map to LCZ map.
2. Set Method to simple (or detailed for the morphology-based estimate).
3. Choose a Figure style and output paths for Heat flux raster and Figure (PNG).
4. Click Run.

**What you get.** A GeoTIFF of QF in W/m² aligned to the LCZ map, plus a figure. NoData pixels (class 0) receive QF = 0 and are excluded from statistics. These are class-based estimates, not metered emissions.

**Key terms.**

- **Anthropogenic heat flux** — heat released by human activity (traffic, buildings, industry, metabolism), in watts per square metre (W/m²).
- **LCZ map** — a GeoTIFF whose pixel values are LCZ class codes 1–17. Value 0 means no data. LCZ4QGIS writes it with the official LCZ colour table.
- **BSF** — the share of ground covered by buildings (0–1).
- **ISF** — the share of sealed ground (roofs, roads, pavement; 0–1).
- **HRE** — the mean height of obstacles such as buildings and trees that slow the wind near the ground, in metres.

**Related tools.** [Get LCZ parameters (34 morphological and thermal)](#lcz_get_parameters), [Thermal comfort (UTCI)](#lcz_utci), [Plot LCZ vs. continuous variable](#plot_lcz_relationship)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/local/lcz_thermal.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/07_thermal_comfort_anthropogenic_heat.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/07_thermal_comfort_anthropogenic_heat.pt.ipynb) · [Anjos et al. (2025), LCZ4r / LCZ4py workflow paper](https://www.nature.com/articles/s41598-025-92000-0) · [Stewart & Oke (2012), LCZ classes](https://doi.org/10.1175/BAMS-D-11-00019.1)

---

### 10 - Drought indices (2 tools)

<a id="lcz_climate_compute_spi"></a>

#### SPI (Standardised Precipitation Index)

`lcz_climate_compute_spi()` · Group: 10 - Drought indices · `SPI table (CSV)` — table, CSV.

Computes the Standardised Precipitation Index (SPI) at one or more accumulation scales from a monthly rainfall table.

**When to use it.** Use this after you have a monthly rainfall table with a date column, a rainfall column and, ideally, a location/group column (for example one code per city or station). Common scales are 1, 3, 6 and 12 months. Set a reference period if your record is long enough; WMO recommends at least 30 years for a stable fit.

**Example — Compute SPI for a monthly rainfall record**

1. Prepare a table with monthly date, rainfall in mm and a location code; connect it to Monthly observations table.
2. Choose the Date field, Rainfall field (mm) and Group/location field. Leave the group field empty only if the table describes a single place.
3. Keep Scales at 1,3,6,12 and optionally fill Reference start and Reference end (for example 1991-01-01 to 2020-12-31).
4. Set the output path for SPI table (CSV) and click Run.

**What you get.** A CSV table with the original columns plus one SPI column per scale. Negative values mean drier than the reference, positive values wetter: about −1 is moderately dry, −1.5 severely dry and −2 or below extremely dry. Keep the same reference period when comparing places or periods.

**Key terms.**

- **SPI** — a precipitation-only drought index in standard deviations from a long-term reference. Negative values mean drier than normal; −1 or below is usually read as dry.
- **Reference period** — the baseline years used to fit a drought or climate index. Indices are comparable only when computed against the same reference period; WMO recommends at least 30 years when available.
- **CHIRPS** — Climate Hazards Group InfraRed Precipitation with Station data, a quasi-global rainfall dataset at about 5.5 km resolution.

**Related tools.** [SPEI (Standardised Precipitation-Evapotranspiration Index)](#lcz_climate_compute_spei), [Drought index (PDSI) on the LCZ grid](#lcz_grid_pdsi), [CHIRPS rainfall on the LCZ grid](#lcz_grid_chirps)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/local/lcz_climate_compute_spi.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/08_drought_indices_spi_spei.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/08_drought_indices_spi_spei.pt.ipynb) · [WMO — Standardized Precipitation Index user guide](https://www.droughtmanagement.info/literature/WMO_standardized_precipitation_index_user_guide_en_2012.pdf)

---

<a id="lcz_climate_compute_spei"></a>

#### SPEI (Standardised Precipitation-Evapotranspiration Index)

`lcz_climate_compute_spei()` · Group: 10 - Drought indices · `SPEI table (CSV)` — table, CSV.

Computes the Standardised Precipitation–Evapotranspiration Index (SPEI) from monthly rainfall and potential evapotranspiration (PET).

**When to use it.** Use SPEI instead of SPI when temperature and water demand matter. With PET method column, provide a monthly PET column in mm. With Thornthwaite, provide a monthly mean temperature column in °C and LCZ4py derives PET. A location/group column is recommended when the table has several places.

**Example — Compute SPEI from rainfall and temperature**

1. Prepare a monthly table with date, rainfall (mm), mean temperature (°C) and a location code; connect it to Monthly observations table.
2. Choose the Date field, Rainfall field (mm) and Group/location field.
3. Set PET method to thornthwaite and choose Temperature field (C). For the column method, choose PET field (mm) instead.
4. Keep Scales at 1,3,6,12, optionally set the reference period, choose the output path for SPEI table (CSV) and click Run.

**What you get.** A CSV table with the original columns plus one SPEI column per scale. Negative values indicate water deficit relative to the reference, positive values water surplus. SPEI responds to both rainfall and evaporative demand, so it can differ from SPI in warming climates.

**Key terms.**

- **SPEI** — a drought index that compares precipitation minus potential evapotranspiration with a long-term reference. Negative values mean water deficit.
- **SPI** — a precipitation-only drought index in standard deviations from a long-term reference. Negative values mean drier than normal; −1 or below is usually read as dry.
- **PET** — the atmospheric demand for water loss through evaporation and plant transpiration, in millimetres. It is the water-demand term in SPEI.
- **Reference period** — the baseline years used to fit a drought or climate index. Indices are comparable only when computed against the same reference period; WMO recommends at least 30 years when available.

**Related tools.** [SPI (Standardised Precipitation Index)](#lcz_climate_compute_spi), [Drought index (PDSI) on the LCZ grid](#lcz_grid_pdsi), [CHIRPS rainfall on the LCZ grid](#lcz_grid_chirps)

**Sources and tutorials.** [Source code (LCZ4py)](https://github.com/ByMaxAnjos/LCZ4py/blob/main/LCZ4py/local/lcz_climate_compute_spei.py) · [Tutorial notebook (English, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/08_drought_indices_spi_spei.en.ipynb) · [Tutorial notebook (português, Colab)](https://colab.research.google.com/github/ByMaxAnjos/LCZ4py/blob/main/notebooks/local/08_drought_indices_spi_spei.pt.ipynb) · [Vicente-Serrano et al. (2010), SPEI paper](https://doi.org/10.1175/2009JCLI2909.1) · [WMO — Standardized Precipitation Index user guide](https://www.droughtmanagement.info/literature/WMO_standardized_precipitation_index_user_guide_en_2012.pdf)

---

## License and credits

LCZ4QGIS is developed by Max Anjos and builds on [LCZ4py](https://github.com/ByMaxAnjos/LCZ4py) and the [LCZ4r](https://github.com/ByMaxAnjos/LCZ4r) R package. The LCZ scheme comes from Stewart & Oke (2012); the LCZ4r / LCZ4py workflow is described in Anjos et al. (2025).

Data products keep their own licences and attribution requirements — check the dataset link on each tool page before publishing results.
