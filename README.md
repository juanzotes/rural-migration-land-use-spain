# RurIm Escape

**Beyond the narrative of decline: mapping which rural Spanish municipalities are actually recovering, and why.**

![Python](https://img.shields.io/badge/python-3.11+-blue.svg) ![R](https://img.shields.io/badge/R-4.6+-276DC3.svg) ![Status](https://img.shields.io/badge/status-active-brightgreen.svg) ![License](https://img.shields.io/badge/license-MIT-lightgrey.svg) [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21076780.svg)](https://doi.org/10.5281/zenodo.21076780)

## The Question

Is rural Spain actually depopulating as a whole, or does that aggregate narrative hide a much more uneven reality — some municipalities genuinely recovering, most still emptying out? Specifically: when did the post-2010s rural migration reversal actually begin, is the recovery reaching remote rural areas or is it just peri-urban sprawl relabelled as "rural revival," and what socioeconomic and territorial conditions distinguish the municipalities that turn around from the ones that keep declining?

## Key Findings

*(from the Paper 1 manuscript, submitted to* Ecology & Society*, under review — see [Dataset & Citation](#dataset--citation) below)*

- The migration turning point for municipalities under 5,000 inhabitants is independently confirmed at **2018** via estimated migration balance (Padrón minus natural increase). Net population change itself only turns positive from **2020** — a ~2-year lag caused by the structural vegetative deficit of an aged rural population, meaning register-only indicators understate how early the recovery actually started.
- Post-2018 recovery is **spatially structured, not generalised**: across the 6,717 rural municipalities analysed, 44.9% are in structural decline, 32.6% are "reverters" (declined in 2010–2017, grew in 2018–2025), 18.0% are "dynamisers" (grew in both periods), and 4.6% lost their earlier gains.
- **Rural-Accessible** municipalities fully reverse trend (−7.4% → +1.5% cumulative change), while **Rural-Remote** ones stay negative (−12.1% → −2.8%) — most of the national-level improvement is driven by peri-urban residential expansion near cities, not remote rural revival.
- Local Moran's I (LISA) isolates genuine "neo-rural" hotspots — municipalities growing against a declining neighbourhood (HL quadrant) — which are proportionally more common in Rural-Remote (3.8%) than Rural-Accessible (1.9%). Of the 59 truly remote municipalities (>60 km from any urban/intermediate centre), only 18 grew in 2018–2025, concentrated in the Serranía Celtibérica, the Valle de Arán, and El Hierro.
- Recovering municipalities are systematically younger, have larger households, and a higher share of foreign-born residents than declining ones (PERMANOVA on 16 PCA components, R² = 0.092 overall, p < 0.001; stronger separation in Rural-Accessible, R² = 0.120, than Rural-Remote, R² = 0.037). Natural capital (forest cover, protected areas) is statistically independent of this ageing/household gradient and only plausibly drives recovery in the most extreme periphery.

## Data Sources

| Dataset | Source | Coverage | Format |
|---------|--------|----------|--------|
| Padrón Municipal (population register) | [INE](https://www.ine.es/dynt3/inebase/es/index.htm?padre=517) — JSON API | 8,132 municipalities, 1996–2025 | CSV → harmonized panel |
| Municipal administrative boundaries | [IGN Centro de Descargas](https://centrodedescargas.cnig.es/CentroDescargas/index.jsp) | 2024 boundaries, EPSG:4258 | Shapefile → GeoPackage |
| Natural Population Movement (MNP) | INE | Municipal level, annual, 1998–2024 | CSV |
| SIDAMUN socioeconomic database | [MITERD](https://www.miteco.gob.es/es/reto-demografico/analisis-obervatorio.html) — obtained directly from MITERD's Sub-Directorate General for Analysis, Planning and Aid (Feb 2026) | 44 variables across 6 thematic blocks (demographic, economic, services, housing, physical & natural environment) | CSV |
| Goerlich et al. (2016) rural–urban typology | [Zenodo, doi:10.5281/zenodo.11110545](https://doi.org/10.5281/zenodo.11110545) | 6-category classification, all 8,132 municipalities (Urban-Closed/Open, Intermediate-Closed/Open, Rural-Accessible, Rural-Remote) | CSV |

Full dataset provenance, download instructions, and licensing are documented in [docs/data_sources.md](docs/data_sources.md).

## Methods

The analysis follows the five-step pipeline of the Paper 1 manuscript:

0. **Spatial framework** — Integrate the Goerlich et al. (2016) rural–urban typology for all 8,132 municipalities (Rural-Remote n=2,838; Rural-Accessible n=3,885).
1. **Demographic dynamics** — Compute annual net population change (Padrón) and estimated migration balance (Padrón − natural increase from MNP); independently confirm the 2018 migration turning point for municipalities <5,000 inhabitants.
2. **Period-based analysis** — Cumulative % variation and CAGR for two symmetric 8-year periods, Period A (2010–2017) and Period B (2018–2025), by typology and municipal size class.
3. **Behavioural group classification** — Assign each rural municipality to one of four mutually exclusive groups (Dynamisers, Reverters, Loses in B, Structural decline) by the sign of cumulative change in each period.
4. **Spatial hotspot identification** — Local Moran's I (LISA) on Queen contiguity weights (9,999 permutations, p < 0.05) to classify HH/HL/LH/LL quadrants; connected-component cluster analysis (NetworkX); a peri-urban proximity variable (60 km threshold) to separate metropolitan spillover from genuine isolated recovery.
5. **Socioeconomic characterisation** — Join SIDAMUN (44 variables) to the behavioural groups; PCA (16 components, 81.7% variance) and PERMANOVA (999 permutations, Bonferroni-corrected pairwise comparisons) as the main-text multivariate analysis, with Kruskal–Wallis and Firth-corrected logistic regression as supplementary characterisation, all stratified by Rural-Accessible vs. Rural-Remote.

**Visualization:** static thematic maps and time-series figures (Matplotlib/Seaborn), interactive Folium web maps, and R-generated forest plots, biplots and summary tables for the statistical models.

**Tools used:** Python (pandas, GeoPandas, Shapely, PyProj, Fiona, Matplotlib, Seaborn, Plotly, Folium, Contextily, OSMnx, Rasterio, SciPy, NetworkX), R (vegan for PERMANOVA/betadisper, PCA, Firth logistic regression, forest plots), Jupyter notebooks.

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
- **Paper 1:** *"Beyond the narrative of decline: municipal-scale heterogeneity and socioeconomic drivers of rural demographic dynamics in Spain (2010–2025)"* — analysis complete (all five pipeline steps: spatial framework, demographic dynamics, period-based classification, spatial hotspots, socioeconomic characterisation), manuscript **submitted to *Ecology & Society*, currently under review**, with the underlying dataset published on Zenodo (see below).
- **Paper 2 (upcoming, same repo):** study area definition initialized (`notebooks/paper 2/`). This second paper will link land use change to the demographic trajectories established in Paper 1 — integrating Corine Land Cover (baseline 2018, change detection once CLC 2024 is released) and Sentinel-2 NDVI/NDWI/NDBI indices, using the `data/landuse/` and `data/remote_sensing/` folders already reserved for it.
- **Also planned:** service-accessibility integration — see [docs/data_sources.md](docs/data_sources.md) for status.

## Dataset & Citation

The demographic and socioeconomic dataset underlying Paper 1 — all 8,132 Spanish municipalities, 1996–2025 — was compiled for open peer review of the Paper 1 manuscript and published in open access on Zenodo:

**Zotes Orcajo, J.** (2026). *Spanish Rural Municipalities Demographic Trajectories and Socioeconomic Characterisation Dataset (1996–2025)* (Version 1.0.0) [Data set]. Zenodo. [https://doi.org/10.5281/zenodo.21076780](https://doi.org/10.5281/zenodo.21076780)

Supervised by Elena Daniela Concepción Cuevas (University of Basel) and Cristina Herrero de Jáuregui (Universidad Complutense de Madrid). Local copies (international and Spanish-locale formats) are in [data/demography/](data/demography/); the export pipeline is `notebooks/paper 1/p5a_clean_exportzenodo.ipynb`.

## What I Learned

Building a 30-year municipal panel from INE's Padrón meant reconciling hundreds of municipality code changes, mergers and "ghost" codes that don't behave consistently across years — a reminder that most of the effort in a longitudinal spatial dataset goes into harmonization, not analysis. Applying Local Moran's I on top of that panel also made clear how misleading a single aggregate number can be: national statistics showing "rural recovery" are true but mostly driven by peri-urban municipalities within commuting distance of cities — the genuinely isolated recovery deep in Rural-Remote Spain is real, statistically distinct, and much smaller than the headline trend suggests.

---

*Author: Juan Zotes Orcajo. Part of the RurIm Escape project on rural migration and land use change in Spain.*
