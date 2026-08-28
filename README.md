# RurIm Escape

**Geospatial analysis of rural migration and demographic recovery across Spanish municipalities (1996–2025).**

![Population variation map](data/maps/map_2018_2021_population_variation.png)
*Net population variation by municipality, 2018–2021 — one of the periods analyzed to trace Spain's rural demographic turning point.*

![Python](https://img.shields.io/badge/python-3.11+-blue.svg) ![R](https://img.shields.io/badge/R-4.6+-276DC3.svg) ![Status](https://img.shields.io/badge/status-active-brightgreen.svg) ![License](https://img.shields.io/badge/license-MIT-lightgrey.svg) [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21076780.svg)](https://doi.org/10.5281/zenodo.21076780)

## The Question

Is rural Spain actually depopulating, or are some rural areas quietly recovering — and if so, which ones, and why? Specifically: around what point in time did the decades-long rural exodus start to reverse in accessible rural municipalities, and how do those recovering places differ socioeconomically from rural municipalities that keep losing population?

## Key Findings

- Register-based population change in Spanish municipalities shows a clear demographic turning point around **2018**, splitting the analysis into pre- (2010–2017) and post-turning-point (2018–2025) periods.
- **Rural-Accessible** municipalities (within commuting range of urban centers) show markedly different post-2018 trajectories than **Rural-Remote** ones — the former increasingly gain population while the latter largely continue to decline.
- Local Moran's I (LISA) identifies statistically significant spatial clusters and outliers of demographic growth, revealing that recovery is spatially clustered rather than randomly scattered across rural Spain.
- Socioeconomic characterization (income, labour market, housing, services, physical environment) using the SIDAMUN database shows that recovering ("dynamiser") rural municipalities differ systematically from declining ("reverter") ones on variables beyond simple accessibility, quantified via PCA, PERMANOVA, and logistic regression within the Goerlich rural–urban typology.

## Data Sources

| Dataset | Source | Coverage | Format |
|---------|--------|----------|--------|
| Padrón Municipal (population register) | [INE](https://www.ine.es/dynt3/inebase/es/index.htm?padre=517) — JSON API | 8,131 municipalities, 1996–2025 | CSV → harmonized panel |
| Municipal administrative boundaries | [IGN Centro de Descargas](https://centrodedescargas.cnig.es/CentroDescargas/index.jsp) | 2024 boundaries, EPSG:4258 | Shapefile → GeoPackage |
| Natural Population Movement (MNP) | INE | National/regional, annual | CSV |
| SIDAMUN socioeconomic database | MITERD (2023) | Demographic, economic, housing, services, environment variables | CSV |
| Goerlich rural–urban typology | Goerlich et al. | Municipal classification (Rural-Accessible / Rural-Remote / Intermediate / Urban) | CSV |

Full dataset provenance, download instructions, and licensing are documented in [docs/data_sources.md](docs/data_sources.md).

## Methods

1. **Data acquisition** — Download, parse and harmonize the historical INE Padrón Municipal series (1996–2025) via the INE JSON API, resolving municipality code changes, ghost codes, and inconsistent year coverage.
2. **Spatial & demographic analysis** — Compute municipality-year attributes (population, density, sex ratio) from official boundary geometries; estimate net register variation and derive migration balance from MNP statistics; define symmetric pre/post periods around the 2018 turning point; detect spatial hotspots and local outliers with Local Moran's I (LISA); characterise socioeconomic structure with PCA, PERMANOVA and logistic regression.
3. **Visualization** — Static thematic maps and time-series figures (Matplotlib/Seaborn), interactive Folium web maps, and R-generated forest plots and summary tables for the statistical models.

**Tools used:** Python (pandas, GeoPandas, Shapely, PyProj, Fiona, Matplotlib, Seaborn, Plotly, Folium, Contextily, OSMnx, Rasterio, SciPy), R (PERMANOVA, PCA, logistic regression, forest plots), Jupyter notebooks.

## How to Run

```bash
# Clone the repository
git clone https://github.com/juanzotes/rural-migration-land-use-spain.git
cd rural-migration-land-use-spain

# Set up Python environment
python3 -m venv .venv
source .venv/bin/activate        # or .venv\Scripts\activate on Windows
pip install -r requirements.txt

# Launch the notebooks
jupyter lab
```

**Recommended workflow:**

1. **Data preparation** (if reprocessing from raw INE data) — run in order from `notebooks/shared/`:
   `000_environment_check.ipynb` → `00_geographic_administrative_hierarchy.ipynb` → `01_data_cleaning_padron_historico.ipynb` → `02_demography_population_density.ipynb` → `03_demography_sex_ratio.ipynb` → `04_population_variation_analysis.ipynb`
2. **Paper 1 analysis** — from `notebooks/paper 1/`, start with `p0_goerlich_typology_integration.ipynb`, then follow the thematic sequence: `p1a` (rural recovery) → `p1b` (migration balance) → `p1c` (comparison) → `p2` (periods) → `p3` (demographic characterization) → `p4` (spatial hotspots) → `p5a` (LISA & socioeconomic characterization). R scripts `p5b`–`p5d` run the explanatory modelling, PCA and PERMANOVA.
3. **Paper 2** — study area definition in `notebooks/paper 2/s0_study_area_definition.ipynb` (in progress).

## Project Structure

```
rural-migration-land-use-spain/
├── data/
│   ├── demography/         ← Padrón, MNP, sex ratio, Zenodo-ready dataset exports
│   ├── spatial/             ← administrative hierarchy & boundary geometries (GeoPackage)
│   ├── typology/            ← Goerlich rural–urban typology
│   ├── maps/                ← static population-variation maps + interactive Folium map
│   └── landuse/, remote_sensing/, services/, agriculture_livestock/  ← reserved for future integrations
├── docs/
│   ├── data_sources.md      ← full dataset provenance and licensing
│   └── ine_request_doc-01_2026.md
├── notebooks/
│   ├── shared/               ← data cleaning & indicator-building pipeline
│   ├── paper 1/               ← rural recovery / migration balance / LISA / socioeconomic analysis (Python + R)
│   └── paper 2/                ← study area definition (in progress)
├── figures/                  ← manuscript figures, organized by analysis section
├── outputs/gis_exercise_maps/  ← generated map visualizations & summary statistics
├── scripts/compute_multi_interval_variation.py
├── requirements.txt
└── LICENSE
```

## Current Status

- **Data preparation:** complete for demography, spatial, and typology workflows.
- **Paper 1:** all five analysis sections complete (rural recovery, migration balance, demographic characterization, spatial hotspots, socioeconomic analysis), with the underlying dataset published on Zenodo (see below).
- **Paper 2 (upcoming, same repo):** study area definition initialized (`notebooks/paper 2/`). This second paper will link land use change to the demographic trajectories established in Paper 1 — integrating Corine Land Cover (baseline 2018, change detection once CLC 2024 is released) and Sentinel-2 NDVI/NDWI/NDBI indices, using the `data/landuse/` and `data/remote_sensing/` folders already reserved for it.
- **Also planned:** service-accessibility integration — see [docs/data_sources.md](docs/data_sources.md) for status.

## Dataset & Citation

The demographic and socioeconomic dataset underlying Paper 1 — all 8,132 Spanish municipalities, 1996–2025 — was compiled for open peer review of the Paper 1 manuscript and published in open access on Zenodo:

**Zotes Orcajo, J.** (2026). *Spanish Rural Municipalities Demographic Trajectories and Socioeconomic Characterisation Dataset (1996–2025)* (Version 1.0.0) [Data set]. Zenodo. [https://doi.org/10.5281/zenodo.21076780](https://doi.org/10.5281/zenodo.21076780)

Supervised by Elena Daniela Concepción Cuevas (University of Basel) and Cristina Herrero de Jáuregui (Universidad Complutense de Madrid). Local copies (international and Spanish-locale formats) are in [data/demography/](data/demography/); the export pipeline is `notebooks/paper 1/p5a_clean_exportzenodo.ipynb`.

## What I Learned

Building a 30-year municipal panel from INE's Padrón meant reconciling hundreds of municipality code changes, mergers and "ghost" codes that don't behave consistently across years — a reminder that most of the effort in a longitudinal spatial dataset goes into harmonization, not analysis. Applying Local Moran's I on top of that panel also made clear how much a purely aggregate national trend (rural decline) can hide: the LISA clusters showed the 2018 recovery is real but geographically concentrated, not a uniform nationwide shift.

---

*Author: Juan Zotes Orcajo. Part of the RurIm Escape project on rural migration and land use change in Spain.*
