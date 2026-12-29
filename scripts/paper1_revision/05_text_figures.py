"""Figures quoted in the text that are not in the other outputs.
Usage: python code/05_text_figures.py      (uses data/ and output/municipal_results.csv; writes output/)
migration_offset.csv    Residents added by migration for every 100 lost through natural change, 2010-2016, 2018-2024 and 2018-2025.
isolated_growth.csv     Municipalities whose neighbours lose population on average, and share of them that grew (Period B).
earlier_migration.csv   Share of municipalities with a positive migration balance in 1998-2009.
"""
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "output"
s = pd.read_csv(ROOT / "data/municipal_series.csv"); r = pd.read_csv(OUT / "municipal_results.csv")
s = s.merge(r[["mun_code", "group", "change_B"]], on="mun_code", how="left")
q = pd.read_csv(ROOT / "data/queen_contiguity.csv")
q = pd.concat([q, q.rename(columns={"mun_a": "mun_b", "mun_b": "mun_a"})]).drop_duplicates()
s["neighbours_B"] = s.mun_code.map(q.assign(v=q.mun_b.map(r.set_index("mun_code").change_B)).groupby("mun_a").v.mean())
for y in range(1998, 2026): s[f"mig_{y}"] = s[f"pop_{y+1}"] - s[f"pop_{y}"] - s[f"nat_{y}"]
u = s[s.typology.str.startswith("Rural")]; k = u[u.group.notna()]

def offset(g, a, b):
    m = sum(g[f"mig_{y}"].sum() for y in range(a, b)); n = sum(g[f"nat_{y}"].sum() for y in range(a, b))
    return m, n, -100 * m / n if m > 0 > n else None
R = [("Rural", "All", "2010-2016", *offset(u, 2010, 2017)), ("Rural", "All", "2018-2024", *offset(u, 2018, 2025)), ("Rural", "All", "2018-2025", *offset(u, 2018, 2026))]
for t, g in u.groupby("typology"): R += [(t, "All", "2010-2016", *offset(g, 2010, 2017)), (t, "All", "2018-2024", *offset(g, 2018, 2025)), (t, "All", "2018-2025", *offset(g, 2018, 2026))]
for (t, c), g in k.groupby(["typology", "group"]): R.append((t, c, "2018-2024", *offset(g, 2018, 2025)))
A = pd.DataFrame(R, columns=["typology", "group", "period", "migration", "natural_change", "added_per_100_lost"]).round(1)
B = pd.DataFrame([(t, len(g), 100 * (g.neighbours_B < 0).mean(), 100 * (g[g.neighbours_B < 0].change_B > 0).mean()) for t, g in k.groupby("typology")],
                 columns=["typology", "n", "neighbours_decline_pct", "of_those_grew_pct"]).round(1)
e = k.assign(m=sum(k[f"mig_{y}"] for y in range(1998, 2010))).dropna(subset=["m"])
C = pd.DataFrame([(t, c, len(g), 100 * (g.m > 0).mean()) for t, z in [("Rural", e), *e.groupby("typology")] for c, g in z.groupby("group") if c in ("Reverter", "Structural decline")],
                 columns=["typology", "group", "n", "gained_migrants_pct"]).round(1)
for n, x in (("migration_offset", A), ("isolated_growth", B), ("earlier_migration", C)): x.to_csv(OUT / f"{n}.csv", index=False); print(x.to_string(index=False), "\n")
