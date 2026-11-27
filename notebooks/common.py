"""Shared settings and helper functions for the Finland wind and solar notebooks.

Every notebook in this folder imports from here, so assumptions and paths are defined exactly once.
"""
import urllib.request
import warnings
import zipfile
from pathlib import Path

import geopandas as gpd
import rasterio as rio
from atlite.gis import ExclusionContainer

warnings.filterwarnings("ignore")   # hides harmless deprecation notices to keep the notebooks readable

# --- folders (relative to the notebooks/ folder) -------------------------------------
DATA = Path("../data")
FIGURES = Path("../figures")
RESULTS = Path("../results")
for _folder in (DATA, FIGURES, RESULTS):
    _folder.mkdir(exist_ok=True)

# --- input files (downloaded separately, see README) ---------------------------------
COUNTRIES_URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_countries.geojson"
COUNTRIES_FILE = DATA / "ne_10m_admin_0_countries.geojson"        # Natural Earth country outlines (public domain)
CUTOUT_FILE = DATA / "FINLAND-2025-era5.nc"                       # created by 00_download_era5.ipynb
CORINE_ZIP = DATA / "Results" / "u2018_clc2018_v2020_20u1_raster100m.zip"
CORINE_DIR = DATA / "corine"
CORINE_FILE = CORINE_DIR / "u2018_clc2018_v2020_20u1_raster100m" / "DATA" / "U2018_CLC2018_V2020_20u1.tif"
NATURA_FILE = DATA / "Natura2000_end2021_rev1.gpkg"               # all of Europe (1.2 GB)
NATURA_FI_FILE = DATA / "natura2000_finland.gpkg"                 # Finland only (created by notebook 01)
A_WIND_FILE = DATA / "A_wind_scenarioB.nc"                        # cached availability matrices (notebook 02)
A_PV_FILE = DATA / "A_pv_scenarioA.nc"

# --- land eligibility rules ------------------------------------------------------------
CRS_M = 3035                        # European equal-area projection (metres)
CELL_M = 100                        # eligibility grid: 100 m x 100 m cells
CORINE_NODATA = -128                # "no data" value of the CORINE file
URBAN_CODES = [1, 2, 3, 4, 5, 6]    # urban, industrial, roads/rail, ports, airports
URBAN_BUFFER_M = 800                # nothing is built within 800 m of those
FARMLAND = [12, 13, 18, 19, 20, 21]                 # scenario A (used for solar)
ALLOWED_B = FARMLAND + [23, 24, 25, 29]             # scenario B: + forests and woodland-shrub (used for wind)

# --- technology assumptions ----------------------------------------------------------------
WIND_DENSITY = 3.0                  # MW per km² of eligible land
PV_DENSITY = 5.0                    # MW per km² of eligible land
UTILISATION = 1.0                   # share of eligible land actually built (1.0 = theoretical ceiling)
WIND_TURBINE = "NREL_ReferenceTurbine_2020ATB_5.5MW"        # 120 m hub height
PV_PANEL = "CSi"                                            # crystalline silicon
PV_ORIENTATION = {"slope": 30.0, "azimuth": 180.0}          # 30° tilt, facing south

# --- data-centre analysis ----------------------------------------------------------------------
LOAD_MW = 1000.0                    # a flat 1 GW data centre
TODAY_WIND_GW = 9.4                 # Finland's wind fleet, end of 2025 (Renewables Finland)


def load_finland():
    """Finland's outline in degrees (matches the weather grid) and in metres (matches the land data)."""
    if not COUNTRIES_FILE.exists():                                      # downloaded once (13 MB)
        urllib.request.urlretrieve(COUNTRIES_URL, COUNTRIES_FILE)
    countries = gpd.read_file(COUNTRIES_FILE).set_index("ISO_A2_EH")     # Natural Earth 1:10m, EPSG:4326
    finland_deg = countries.loc[["FI"]]
    finland = finland_deg.to_crs(CRS_M)
    return finland_deg, finland


def open_corine():
    """Open the CORINE land-cover raster (Europe, 100 m cells); unzips it first if necessary."""
    if not CORINE_FILE.exists():
        with zipfile.ZipFile(CORINE_ZIP) as z:
            z.extractall(CORINE_DIR)
    return rio.open(CORINE_FILE)            # opened lazily: no cell values are loaded yet


def build_excluder(clc, allowed_codes):
    """The rulebook of one scenario, applied on the 100 m grid."""
    if not NATURA_FI_FILE.exists():
        raise FileNotFoundError("Run 01_land_eligibility.ipynb first: it creates the Finland Natura2000 file.")
    excluder = ExclusionContainer(crs=CRS_M, res=CELL_M)
    excluder.add_geometry(NATURA_FI_FILE)                                          # rule 1: protected areas
    excluder.add_raster(clc, codes=URBAN_CODES, crs=CRS_M,
                        buffer=URBAN_BUFFER_M, nodata=CORINE_NODATA)               # rule 2: urban land + buffer
    excluder.add_raster(clc, codes=allowed_codes, crs=CRS_M, invert=True,
                        nodata=CORINE_NODATA)                                      # rule 3: only these land types
    return excluder
