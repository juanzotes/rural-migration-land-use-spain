"""Migration balance, trajectory groups, components of change and LISA.
Usage: python code/01_trajectories.py      (from the package folder; writes to output/)
Tested with Python 3.13, numpy, pandas, libpysal, esda.

Dates: the Municipal Register refers to 1 January and natural change to the calendar year, so the
balance for calendar year t is  M[t] = P[t+1] - P[t] - N[t].
"""
from pathlib import Path
import numpy as np, pandas as pd
from libpysal.weights import W
from esda.moran import Moran, Moran_Local

ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "output"; OUT.mkdir(exist_ok=True)
d = pd.read_csv(ROOT / "data/municipal_series.csv", dtype={"mun_code": str}).set_index("mun_code")
P = pd.DataFrame({y: d[f"pop_{y}"] for y in range(1998, 2027)}); N = pd.DataFrame({y: d[f"nat_{y}"] for y in range(1998, 2026)})
RR, RA = "Rural-Remote", "Rural-Accessible"; rural = d.typology.isin([RR, RA])

# 1. Annual balances
sets = {"<5,000 inhabitants (2020)": P[2020] < 5000, RR: d.typology == RR, RA: d.typology == RA}
rows = [(n, t, (P[t + 1] - P[t] - N[t])[s].sum(), N[t][s].sum()) for n, s in sets.items() for t in range(1998, 2026)]
pd.DataFrame(rows, columns=["group", "year", "migration_balance", "natural_change"]).to_csv(OUT / "annual_balances.csv", index=False)

# 2. Trajectories: A = 1 Jan 2010 to 1 Jan 2017; B = 1 Jan 2018 to 1 Jan 2025
a, b = (P[2017] / P[2010] - 1) * 100, (P[2025] / P[2018] - 1) * 100
#    Growth is a change above zero and loss a change below zero. Municipalities with no change in A or B are set apart.
g = pd.Series(np.select([(a > 0) & (b > 0), (a < 0) & (b > 0), (a > 0) & (b < 0), (a < 0) & (b < 0), a.notna() & b.notna()],
                        ["Dynamiser", "Reverter", "Loses in B", "Structural decline", "No change"], ""), d.index).replace("", np.nan)
pd.crosstab(d.typology, g, margins=True).to_csv(OUT / "groups_by_typology.csv")

# 3. Components of change by group (% of initial population; municipalities without natural-change data are left out)
c = pd.DataFrame({"typology": d.typology, "group": g, "P10": P[2010], "P18": P[2018],
                  "dA": P[2017] - P[2010], "nA": N[list(range(2010, 2017))].sum(axis=1, min_count=7),
                  "dB": P[2025] - P[2018], "nB": N[list(range(2018, 2025))].sum(axis=1, min_count=7)})[rural & g.notna()]
q = []
for k, x in c.groupby(["typology", "group"]):
    xa, xb = x[x.nA.notna()], x[x.nB.notna()]
    q.append((*k, len(x), *(100 * v for v in (xa.nA.sum() / xa.P10.sum(), (xa.dA - xa.nA).sum() / xa.P10.sum(),
                                             xb.nB.sum() / xb.P18.sum(), (xb.dB - xb.nB).sum() / xb.P18.sum()))))
pd.DataFrame(q, columns=["typology", "group", "n", "natural_A", "migration_A", "natural_B", "migration_B"]).round(2).to_csv(OUT / "components.csv", index=False)

# 4. Moran's I and LISA on change in B: Queen contiguity, whole country, 9,999 permutations
k = b.dropna().index; nb = {i: [] for i in k}
for i, j in pd.read_csv(ROOT / "data/queen_contiguity.csv", dtype=str).itertuples(index=False): nb[i].append(j); nb[j].append(i)
w = W(nb, id_order=list(k), silence_warnings=True); w.transform = "r"
m = Moran(b[k].values, w, permutations=999); l = Moran_Local(b[k].values, w, permutations=9999, seed=42)
lab = pd.Series(np.where(l.p_sim < .05, pd.Series(l.q).map({1: "HH", 2: "LH", 3: "LL", 4: "HL"}), "n.s."), k)
pd.crosstab(d.typology[k], lab).to_csv(OUT / "lisa_by_typology.csv")
d[["mun_name", "province", "typology"]].assign(change_A=a, change_B=b, group=g, lisa=lab, lisa_p=pd.Series(l.p_sim, k)).to_csv(OUT / "municipal_results.csv")
print("Rural groups:", g[rural].value_counts().to_dict(), "| Moran's I = %.3f, z = %.2f" % (m.I, m.z_norm)); print(pd.crosstab(d.typology[k], lab).loc[[RA, RR]])
