# Can Finland's wind and sun power the data-centre boom?

**An hourly 2025 model of Finnish wind and solar potential, and what it means for data-centre demand.**
Exploratory student project, built in Python with atlite. A technical ceiling under simple assumptions, not a forecast.

![Summary: seasons, flat-load balance and wind needed](figures/00_summary.png)

## At a glance
- **Land is not the bottleneck.** After simple exclusion rules, 71 % of Finland is eligible for wind (farmland + forest) and 7 % for solar (farmland only). The theoretical ceiling is 708 GW of wind and 116 GW of solar.
- **Wind and solar complement each other.** Wind peaks October to March (capacity factor about 32 % over the year), solar peaks in July (about 10 %).
- **A flat 1 GW data centre needs 8.76 TWh a year.** The best wind-solar mix I tested covers about 73 % of it directly; a 24 GWh battery lifts that to about 89 %; closing the last gap needs weeks of storage or other firm power.
- **Demand growth to 2030** (about 30 TWh in Fingrid's forecast) would need roughly 11 GW of new wind, more than the 9.4 GW built in Finland so far.

## Where could turbines and panels go?
A 100 m cell is *eligible* if it is outside Natura2000 protected areas (12.6 % of Finland), not urban land and not within 800 m of it, and has an allowed land type.

<p align="center">
  <img src="figures/08_eligibility_A.png" width="44%" alt="Scenario A: farmland only">
  <img src="figures/09_eligibility_B.png" width="44%" alt="Scenario B: farmland and forest">
</p>
<p align="center"><sub>Left: scenario A, farmland only (7.0 % eligible, used for solar). Right: scenario B, farmland + forest (71.0 % eligible, used for wind). Green = eligible.</sub></p>

## The weather: wind and sun through 2025
<p align="center">
  <img src="figures/04_mean_wind.png" width="36%" alt="Mean wind speed at 100 m, 2025">
  <img src="figures/11_monthly_capacity_factor.png" width="54%" alt="Monthly capacity factors">
</p>
<p align="center"><sub>Left: mean wind speed at 100 m (ERA5). Right: monthly capacity factor of wind and solar.</sub></p>

![Direct sunlight over the year](figures/05_sunlight.png)

## The data-centre question
Data centres use almost constant power, while wind and solar vary. Two views:

**1. How much wind would the demand scenarios need?**

![Wind needed per demand scenario](figures/13_wind_needed_vs_fleet.png)

**2. How well can wind and solar follow a flat 1 GW load?** The running balance shows winter surplus (line rising) and summer deficit (line falling). Wind alone needs seasonal storage of about 1,185 hours of load; adding solar flattens the swing.

![Running balance of a flat 1 GW load](figures/12_running_balance.png)

## Key results
| | Wind (scenario B) | Solar (scenario A) |
|---|---|---|
| Eligible share of Finland | 71.0 % | 7.0 % |
| Capacity ceiling (all eligible land built) | 708 GW | 116 GW |
| Yearly energy at the ceiling | 2,004 TWh | 105 TWh |
| Capacity factor 2025 | 32.3 % | 10.3 % |

- The wind capacity factor depends strongly on the turbine: 13.9 % (Vestas V90), 21.1 % (V112), 32.3 % (NREL 5.5 MW, 120 m hub).
- Solar tilt barely matters over a year: 10.3 % at 30° and 45°, 9.9 % at 60°.
- The real wind fleet at the end of 2025 (9.4 GW) is about 1.3 % of the modelled ceiling.

| Demand scenario | TWh/year | Wind needed | vs. wind fleet 2025 (9.4 GW) |
|---|---|---|---|
| Data centres 1.5 GW flat | 13.1 | 4.6 GW | 0.49× |
| Data centres 3 GW flat (upper bound) | 26.3 | 9.3 GW | 0.99× |
| Data centres 25 TWh | 25.0 | 8.8 GW | 0.94× |
| All Finnish demand growth to 2030 | 30.5 | 10.8 GW | 1.15× |

**Flat 1 GW load:** the best mix tested (70 % wind / 30 % solar by energy: 2.17 GW wind + 2.91 GW solar) covers 73 % of the load directly. A 24 GWh battery raises this to 88.6 %, a week of storage (168 GWh) to 96 %. Building 25 % more generation cuts the long-term storage gap from 481 to 151 hours of load.

## Method
1. **Land rules** on a 100 m grid (EPSG:3035): Natura2000 protected areas, urban land plus an 800 m buffer, and allowed CORINE land types.
2. **Weather:** ERA5 hourly data for 2025 on a 0.25° grid (45 × 48 cells, about 28 km).
3. **Capacity** per weather cell = eligible share × cell area × density (wind 3 MW/km², solar 5 MW/km²).
4. **Power** with atlite: wind = NREL 5.5 MW reference turbine (120 m hub); solar = crystalline silicon, 30° tilt, facing south.
5. **Data centres:** a flat 1 GW load (8.76 TWh/year) matched hour by hour with wind and solar.

<details>
<summary>More figures: inputs</summary>

<p align="center">
  <img src="figures/06_corine_finland.png" width="40%" alt="CORINE land cover around Finland">
  <img src="figures/07_natura2000_finland.png" width="40%" alt="Natura2000 protected areas in Finland">
</p>
<p align="center"><sub>Left: CORINE 2018 land cover. Right: Natura2000 protected areas.</sub></p>

<p align="center">
  <img src="figures/03_weather_grid.png" width="40%" alt="ERA5 weather grid over Finland">
</p>
<p align="center"><sub>The ERA5 weather grid: each cell holds one wind and one sun value per hour.</sub></p>
</details>

## Assumptions and limitations
- Potentials assume every eligible 100 m cell is built (a ceiling); no grid, permitting, biodiversity or social limits.
- Wind and solar are calculated independently; farmland is eligible for both, so their potentials must not be added.
- Densities (3 and 5 MW/km² of eligible land) and the land-type choices are assumptions; wake losses are not modelled.
- ERA5 cells are about 28 km wide; one weather year (2025) only; snow and shading are ignored.
- The battery analysis uses perfect, lossless storage and ignores the grid and all other power sources.
- Demand figures come from different sources with different definitions (actual use vs. contracted connection capacity).

## Data and sources
- **ERA5** hourly data on single levels, Copernicus Climate Change Service (C3S) Climate Data Store, DOI 10.24381/cds.adbb2d47 (CC-BY). Generated using Copernicus Climate Change Service information (2025). Neither the European Commission nor ECMWF is responsible for any use that may be made of the information it contains. *(Check the exact wording on the dataset's "Citation and attribution" page.)*
- **CORINE Land Cover 2018** (raster 100 m), version 2020_20u1, Copernicus Land Monitoring Service / EEA, DOI 10.2909/960998c1-1870-4e82-8051-6485205ebbac. Modified: clipped to Finland.
- **Natura 2000** (vector), version 2021 revision 1, European Environment Agency, CC-BY 4.0.
- **Country outlines:** Natural Earth, 1:10m Admin 0 Countries (public domain), https://www.naturalearthdata.com
- Wind fleet 2025: Renewables Finland, https://suomenuusiutuvat.fi/en/wind-power-statistics-2025/
- Demand forecast 2030: Fingrid, *Prospects for future electricity production and consumption* (Q3/2025), https://www.fingrid.fi/globalassets/dokumentit/fi/kantaverkko/kantaverkon-kehittaminen/fingrid_energiaennuste-q3-2025-eng.pdf
- Data-centre connections: Fingrid half-year report 2026, https://www.fingrid.fi/en/news/news/2026/fingrid-groups-half-year-report-1.1.30.6.2026/
- Software: atlite, rasterio, geopandas, xarray.

## Repository structure
```
notebooks/
   00_download_era5.ipynb       downloads one year of ERA5 weather for Finland
   01_land_eligibility.ipynb    land rules: which 100 m cells are eligible (maps, shares)
   02_wind_solar_power.ipynb    capacity and hourly wind and solar power, capacity factors, sensitivity checks
   03_data_centres.ipynb        demand scenarios and a flat 1 GW load against wind and solar
   common.py                    shared settings, paths and helper functions
figures/                        figures saved by the notebooks
results/                        hourly wind and solar potential (MW), capacity factors, eligibility shares
environment.yml                 software environment
```
The `data/` folder (ERA5, CORINE, Natura2000; several GB) is not included. See below.

## How to run
1. `conda env create -f environment.yml`, then `conda activate finland-potential`.
2. Free Copernicus CDS account; put your key in `~/.cdsapirc` (never commit it) and accept the ERA5 terms.
3. Download CORINE and Natura2000 (links above) into `data/` (file names as in `notebooks/common.py`).
4. Run the notebooks in order (Kernel → Restart and Run All Cells): `00`, `01`, `02`, `03`.
   All paths and assumptions (land rules, densities, turbine, panel tilt, load) are in `notebooks/common.py`.

## Acknowledgements
Built with [atlite](https://atlite.readthedocs.io). The land-eligibility and weather-to-power workflow follows the open atlite documentation and examples.

## License
MIT for the code (see LICENSE). The data sets keep their own licences (see sources).
