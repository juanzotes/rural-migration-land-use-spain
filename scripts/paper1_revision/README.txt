PAPER 1, 2026 REVISION: ANALYSIS SCRIPTS
Demographic trajectories of Spanish municipalities, 2010-2025


SOFTWARE
Python 3.13 with numpy, pandas, libpysal, esda. For the figures of script 02: geopandas, scipy, matplotlib, pyproj.

CLASSIFICATION
Growth is a change above zero and loss a change below zero. Municipalities with exactly the same population at the start and end of either period (170, of which 162 rural) are set apart as No change and left out of the comparisons between groups.
Stable municipalities (robustness checks): mean annual change within 0.5% in either period.

DATA (not stored in Git: the files are in the Zenodo record of the project; put them in data/ next to code/)
municipal_series.csv      8,132 municipalities: population at 1 January 1998-2026 (INE, Municipal Register), natural
                          change by calendar year 1998-2025 (INE, Natural Population Movement, table 82140) and typology
                          (Reig, Goerlich and Cantarino 2016, doi:10.5281/zenodo.11110545).
                          men_2017, women_2017: population by sex at 1 January 2017.
                          Empty cells: municipality not yet created, or no record.
queen_contiguity.csv      Pairs of neighbouring municipalities (Queen contiguity, IGN boundaries).
lisa_as_published.csv     LISA classification used in the article (ns = not classified).
p5a_rural_analysis_dataset.csv   6,717 rural municipalities with data in both periods: groups, LISA and the 44 candidate variables
                          from SIDAMUN (columns 18 to 61, in the order listed at the top of script 02). Input of scripts 02
                          and 03, written by script 08. SIDAMUN was supplied by the Secretaria General para el Reto Demografico
                          (MITERD) on request, February 2026. Empty cells: not available at source.

CODE (code/)
01_trajectories.py        Balances (Figure 3), groups, components of change, Moran's I, LISA. Runs with the data included.
02_profiles_pca.py        Collinearity filter, PCA, PERMANOVA, dispersion, robustness; Figures 8-11 (comments in Spanish).
03_logistic.py            Logistic models of Tables 8 and A3, and Table 12 (without stable municipalities).
04_conditions_before_2018.py   Table 9 and its models. Runs with the data included.
05_text_figures.py        Other figures quoted in the text (Offset column of Table 4, isolated growth, earlier migration). Runs with
                          the data included, after script 01.
06_tables.py              Table 5, contiguous groups, growth in declining surroundings and Table 10. Needs networkx. After script 01.
07_map_trajectories.py    Figure 6. Needs municipal boundaries (GeoPackage).
08_add_sidamun.py         Reads the SIDAMUN file as received, joins it to the municipal dataset and writes the two published CSV
                          files, the list of variables and the input of scripts 02 and 03.

NOTE ON POPULATION AGED 65+
Earlier versions of the three variables on population aged 65 and over left out people aged 90 and over. They are now
complete. The change affects the logistic model M1 and the sensitivity analyses that use these variables.

NOTE ON LISA
Local significance comes from random permutations. Municipalities close to p = 0.05 can change class with the seed or the
order of the data: script 01 gives 185 rural high-low outliers and the article, 184. Use lisa_as_published.csv to reproduce
the published counts exactly.

