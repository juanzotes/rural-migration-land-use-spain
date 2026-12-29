"""Trajectory groups by size, contiguous groups, growth in declining surroundings and robustness of the classification.
Usage: python code/06_tables.py      (after script 01; uses data/ and output/municipal_results.csv; writes output/)
Growth: change > 0. Loss: change < 0. No change in A or B: set apart. Stable: mean annual change within 0.5% in A or B.
"""
from pathlib import Path
import networkx as nx, numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "output"
d = pd.read_csv(ROOT / "data/municipal_series.csv").set_index("mun_code"); P = {y: d[f"pop_{y}"] for y in range(1998, 2026)}
NAMES = ["Dynamiser", "Reverter", "Loses in B", "Structural decline"]
def groups(a0, a1, b0, b1):
    a, b = P[a1] - P[a0], P[b1] - P[b0]
    return pd.Series(np.select([(a > 0) & (b > 0), (a < 0) & (b > 0), (a > 0) & (b < 0), (a < 0) & (b < 0), a.notna() & b.notna()], NAMES + ["No change"], ""), d.index).replace("", np.nan)
g = groups(2010, 2017, 2018, 2025); a, b = (P[2017] / P[2010] - 1) * 100, (P[2025] / P[2018] - 1) * 100
x = d[["mun_name", "province", "typology"]].assign(group=g, a=a, b=b, p20=P[2020], p18=P[2018], p25=P[2025]); u = x[x.typology.str.startswith("Rural") & g.notna()].copy()
pct = lambda s: (100 * s.value_counts(normalize=True)).reindex(NAMES + ["No change"]).fillna(0)
# by size
u["size"] = pd.cut(u.p20, [-1, 99, 249, 999, 4999, 1e9], labels=["<100", "100-249", "250-999", "1000-4999", "5000+"])
t = pd.crosstab([u.typology, u["size"]], u.group, normalize="index").mul(100).round(1); t.insert(0, "n", u.groupby(["typology", "size"], observed=True).size()); t.to_csv(OUT / "groups_by_size.csv")
# contiguous groups and surroundings
q = pd.read_csv(ROOT / "data/queen_contiguity.csv"); q2 = pd.concat([q, q.rename(columns={"mun_a": "mun_b", "mun_b": "mun_a"})]).drop_duplicates()
u["nb"] = u.index.map(q2.assign(v=q2.mun_b.map(b)).groupby("mun_a").v.mean()); rows = []
for k in NAMES[:2]:
    s = u[u.group == k]; G = nx.Graph(); G.add_nodes_from(s.index); e = q[q.mun_a.isin(s.index) & q.mun_b.isin(s.index)]; G.add_edges_from(e.itertuples(index=False))
    cc = sorted((c for c in nx.connected_components(G) if len(c) > 1), key=len, reverse=True)
    for i, c in enumerate(cc): rows.append((k, i + 1, len(c), "; ".join(f"{p} {n}" for p, n in s.loc[list(c)].province.value_counts().head(5).items())))
pd.DataFrame(rows, columns=["group", "rank", "municipalities", "provinces"]).to_csv(OUT / "contiguous_groups.csv", index=False)
h = u[u.group.isin(NAMES[:2])]; h = h.assign(i=h.nb < 0).groupby(["typology", "group"]).i.agg(["size", "sum", "mean"]); h["mean"] *= 100; h.round(1).to_csv(OUT / "growth_in_declining_surroundings.csv")
# robustness
R = [("Main", len(u), 0., *pct(u.group))]
for n, c in {"2010-2018 / 2018-2025": (2010, 2018, 2018, 2025), "2010-2017 / 2017-2024": (2010, 2017, 2017, 2024), "2010-2016 / 2017-2023": (2010, 2016, 2017, 2023), "2012-2018 / 2019-2025": (2012, 2018, 2019, 2025)}.items():
    k = groups(*c)[u.index]; R.append((n, len(u), 100 * (k != u.group).mean(), *pct(k)))
yr = lambda v: ((1 + v / 100) ** (1 / 7) - 1) * 100
for n, m in {"Excluding stable, 0.5% a year": (yr(u.a).abs() <= .5) | (yr(u.b).abs() <= .5), "Excluding <100 inhabitants (2020)": u.p20 < 100}.items():
    R.append((n, int((~m).sum()), 100 * m.mean(), *pct(u[~m].group)))
R = pd.DataFrame(R, columns=["alternative", "n", "affected_pct", *NAMES, "No change"]).round(1); R.to_csv(OUT / "robustness_groups.csv", index=False)
print(pd.crosstab(u.typology, u.group, margins=True)); print(pd.crosstab(u.typology, u.group, normalize="index").mul(100).round(1)); print(t); print(R.to_string())
print(pd.DataFrame(rows, columns=list("grnp")).groupby("g").agg(c=("r", "size"), mx=("n", "max"))); print(pd.DataFrame(rows).groupby(0).head(6).to_string()); print(pd.read_csv(OUT / "growth_in_declining_surroundings.csv").to_string())
print("zero in A, B, both:", (u.a == 0).sum(), (u.b == 0).sum(), ((u.a == 0) & (u.b == 0)).sum())
