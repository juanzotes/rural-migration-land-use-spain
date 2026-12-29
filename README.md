# RurIm Escape

**Beyond the narrative of decline: mapping which rural Spanish municipalities are recovering, and under what conditions.**

![Python](https://img.shields.io/badge/python-3.11+-blue.svg) ![R](https://img.shields.io/badge/R-4.6+-276DC3.svg) ![Status](https://img.shields.io/badge/status-active-brightgreen.svg) ![License](https://img.shields.io/badge/license-MIT-lightgrey.svg) [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21076779.svg)](https://doi.org/10.5281/zenodo.21076779)

## The Question

Is rural Spain actually depopulating as a whole, or does that aggregate narrative hide a much more uneven reality — some municipalities genuinely recovering, most still emptying out? Specifically: when did the post-2010s rural migration reversal actually begin, is the recovery reaching remote rural areas or is it just peri-urban sprawl relabelled as "rural revival," and what socioeconomic and territorial conditions distinguish the municipalities that turn around from the ones that keep declining?

## Key Findings

*(from the revised Paper 1 manuscripts, December 2026; full tables in [docs/paper1_result_tables.md](docs/paper1_result_tables.md))*

- **2018 marks a gradual return to positive rural migration balances, not a break.** In municipalities under 5,000 inhabitants the estimated balance was negative from 2011 to 2016, close to zero in 2017 (+0.6 thousand) and clearly positive from 2018 (+27.8 thousand; +87.9 thousand in 2025). It had also been positive in 1998–2010.
- **Half of the 6,717 rural municipalities analysed (50.6%) lost population in both periods**; 31.1% are reverters (declined in 2010–2017, grew in 2018–2025), 11.2% dynamisers (grew in both) and 4.6% lost their earlier gains. The remaining 2.4% had no change in one of the periods.
- **Receiving migrants is not enough to grow.** Rural-Accessible municipalities gain population in aggregate (+4.2% in 2018–2025), while Rural-Remote ones still fall (−2.0%) because natural decrease exceeds migration gains.
- **Isolated recovery is subtle.** Municipalities growing amid declining neighbours (LISA high-low) are proportionally more common in Rural-Remote (3.8%) than in Rural-Accessible (1.9%), but the 184 of them add up to 1.2% of rural growth. Only 22 to 31 of them survive a correction for multiple testing.
- **Recovery followed earlier immigration.** 78% of accessible reverters and 65% of remote ones had gained migrants in 1998–2009, against 41% and 37% of the municipalities in structural decline.
- **Current profiles differ modestly.** Growing municipalities are younger, with larger households and more foreign nationals (PERMANOVA on 15 components: R² = 0.072 overall, 0.090 in Rural-Accessible, 0.029 in Rural-Remote). These variables were measured after 2018 and can be a result of migration, so they are descriptive. Forest area is not a robust correlate of growth: the association disappears without municipalities that barely changed (±0.5% a year).

> **Correction (28 December 2026).** Earlier versions of notebook `p1b` paired the population change of one year with the natural change of the next, which shifted the migration balance by one year. The notebook, `p1c` and the dataset export are now corrected. Version 1.0.0 of the Zenodo dataset still carries the old `Mig_balance` columns: use version 2.0.0. **29 December 2026:** the population aged 65 and over computed in `p5a` left out people aged 90 and over; this is corrected in the dataset and in the revised logistic models. The series now runs to 2025, and natural change comes from INE's consolidated table 82140, because the year-by-year tables used in `p1b` had misplaced values for some municipalities, mostly in 2016 and 2017.

## Data Sources

| Dataset | Source | Coverage | Format |
|---------|--------|----------|--------|
| Padrón Municipal (population register) | [INE](https://www.ine.es/dynt3/inebase/es/index.htm?padre=517) — JSON API | 8,132 municipalities, 1996–2026 | CSV → harmonized panel |
| Municipal administrative boundaries | [IGN Centro de Descargas](https://centrodedescargas.cnig.es/CentroDescargas/index.jsp) | 2024 boundaries, EPSG:4258 | Shapefile → GeoPackage |
| Natural Population Movement (MNP) | INE, table 82140 | Municipal level, annual, 1998–2025 | CSV |
| SIDAMUN socioeconomic database | [MITERD](https://www.miteco.gob.es/es/reto-demografico/analisis-obervatorio.html) — obtained directly from MITERD's Sub-Directorate General for Analysis, Planning and Aid (Feb 2026) | 44 variables across 6 thematic blocks (demographic, economic, services, housing, physical & natural environment) | CSV |
| Reig, Goerlich & Cantarino (2016) rural–urban typology | [Zenodo, doi:10.5281/zenodo.11110545](https://doi.org/10.5281/zenodo.11110545) | 6-category classification, all 8,132 municipalities (Urban-Closed/Open, Intermediate-Closed/Open, Rural-Accessible, Rural-Remote) | CSV |

Full dataset provenance, download instructions, and licensing are documented in [docs/data_sources.md](docs/data_sources.md).

## Methods

The analysis follows the five-step pipeline of the Paper 1 manuscript:

0. **Spatial framework** — Integrate the Reig, Goerlich & Cantarino (2016) rural–urban typology for all 8,132 municipalities (Rural-Remote n=2,838; Rural-Accessible n=3,885).
1. **Demographic dynamics** — Compute annual net population change (Padrón) and estimated migration balance by calendar year (population on 1 January t+1 minus 1 January t, minus natural change in t).
2. **Period-based analysis** — Cumulative % variation and CAGR for two symmetric 8-year periods, Period A (2010–2017) and Period B (2018–2025), by typology and municipal size class.
3. **Behavioural group classification** — Assign each rural municipality to one of four mutually exclusive groups (Dynamisers, Reverters, Loses in B, Structural decline) by the sign of cumulative change in each period. Municipalities with exactly zero change in a period form a separate class (No change).
4. **Spatial hotspot identification** — Local Moran's I (LISA) on Queen contiguity weights (9,999 permutations, p < 0.05) to classify HH/HL/LH/LL quadrants; connected-component cluster analysis (NetworkX); a peri-urban proximity variable (60 km threshold) to tell growth near cities from isolated growth.
5. **Socioeconomic characterisation** — Join SIDAMUN (44 variables) to the behavioural groups; PCA (33 variables after a collinearity filter, 15 components, 81.5% of variance) and PERMANOVA (999 permutations, Bonferroni-corrected pairwise comparisons) as the main-text multivariate analysis, with Kruskal–Wallis and Firth-corrected logistic regression as supplementary characterisation, all stratified by Rural-Accessible vs. Rural-Remote.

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
2. **Paper 1 analysis** — from `notebooks/paper 1/`, start with `p0_goerlich_typology_integration.ipynb`, then follow the thematic sequence: `p1a` (rural recovery) → `p1b` (migration balance) → `p1c` (comparison) → `p2` (periods) → `p3` (demographic characterization) → `p4` (spatial hotspots) → `p5a` (LISA & socioeconomic characterization). R scripts `p5b`–`p5d` hold the models of the submitted version (44 variables). **The revised analysis is in [scripts/paper1_revision/](scripts/paper1_revision/)**: trajectories and LISA, PCA and PERMANOVA with collinearity filter, logistic models, and conditions before 2018.
3. **Paper 2** — study area definition in `notebooks/paper 2/s0_study_area_definition.ipynb` (in progress).

## Project Structure

```
rural-migration-land-use-spain/
├── data/
│   ├── demography/         ← Padrón, MNP, sex ratio, Zenodo-ready dataset exports
│   ├── spatial/             ← administrative hierarchy & boundary geometries (GeoPackage)
│   ├── typology/            ← Reig, Goerlich & Cantarino rural–urban typology
│   ├── maps/                ← static population-variation maps + interactive Folium map
│   └── landuse/, remote_sensing/, services/, agriculture_livestock/  ← reserved for future integrations
├── docs/
│   ├── data_sources.md      ← full dataset provenance and licensing
│   ├── paper1_result_tables.md  ← full result tables of the revised Paper 1
│   └── ine_request_doc-01_2026.md
├── notebooks/
│   ├── shared/               ← data cleaning & indicator-building pipeline
│   ├── paper 1/               ← rural recovery / migration balance / LISA / socioeconomic analysis (Python + R)
│   └── paper 2/                ← study area definition (in progress)
├── figures/                  ← manuscript figures, organized by analysis section
├── outputs/gis_exercise_maps/  ← generated map visualizations & summary statistics
├── scripts/
│   ├── compute_multi_interval_variation.py
│   └── paper1_revision/       ← scripts of the revised Paper 1 (December 2026)
├── requirements.txt
└── LICENSE
```

## Current Status

- **Data preparation:** complete for demography, spatial, and typology workflows.
- **Paper 1:** analysis complete and revised in December 2026 after peer review; manuscripts in preparation for resubmission.
- **Paper 2 (upcoming, same repo):** study area definition initialized (`notebooks/paper 2/`). This second paper will link land use change to the demographic trajectories established in Paper 1 — integrating Corine Land Cover (baseline 2018, change detection once CLC 2024 is released) and Sentinel-2 NDVI/NDWI/NDBI indices, using the `data/landuse/` and `data/remote_sensing/` folders already reserved for it.
- **Also planned:** service-accessibility integration — see [docs/data_sources.md](docs/data_sources.md) for status.

## Dataset & Citation

The dataset underlying Paper 1 — demographic series and trajectories, 1998–2025, joined with the SIDAMUN socioeconomic and environmental variables for all 8,132 Spanish municipalities — is published in open access on Zenodo. Version 2.0.0 adds the 2025 migration balance, takes natural change from INE's consolidated table, corrects the migration balance and the population aged 65 and over, sets municipalities with no change apart, recovers the SIDAMUN text variables, and includes the replication scripts and input data. The DOI below covers all versions and leads to the latest one:

**Zotes Orcajo, J.** (2026). *Spanish Municipalities Demographic Trajectories and Socioeconomic Characterisation Dataset (1998–2025)* (Version 2.0.0) [Data set]. Zenodo. [https://doi.org/10.5281/zenodo.21076779](https://doi.org/10.5281/zenodo.21076779)

Supervised by Elena Daniela Concepción Cuevas and Cristina Herrero de Jáuregui (Department of Biodiversity, Ecology and Evolution, Universidad Complutense de Madrid). The data files are not stored in this repository: download them from Zenodo. `notebooks/paper 1/p5a_clean_exportzenodo.ipynb` is the export pipeline of version 1.0.0; the SIDAMUN block of version 2.0.0 is written by `scripts/paper1_revision/08_add_sidamun.py`. The SIDAMUN variables were supplied by the Secretaría General para el Reto Demográfico (MITERD) on request.

## What I Learned

Building a 30-year municipal panel from INE's Padrón meant reconciling hundreds of municipality code changes, mergers and "ghost" codes that don't behave consistently across years — a reminder that most of the effort in a longitudinal spatial dataset goes into harmonization, not analysis. Applying Local Moran's I on top of that panel also made clear how misleading a single aggregate number can be: national statistics showing "rural recovery" are true, but half of rural municipalities keep losing population, and isolated growth in remote areas is much smaller than the headline trend suggests. Checking dates mattered too: the register refers to 1 January and vital statistics to the calendar year, and mixing them shifted the migration series by a year until the December 2026 revision.

---

*Author: Juan Zotes Orcajo. Part of the RurIm Escape project on rural migration and land use change in Spain.*
