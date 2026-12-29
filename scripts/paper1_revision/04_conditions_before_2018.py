"""Conditions before 2018: reverters vs structural decline (Table 9 of the English paper; section 3.4.4 of the Spanish one).
Usage: python code/04_conditions_before_2018.py      (uses data/municipal_series.csv; writes output/)
Rates are annual means per thousand initial inhabitants. P = probability that a reverter exceeds a declining municipality.
Sex ratio needs population by sex: add columns men_2017 and women_2017 (included in the data file).
"""
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "output"; OUT.mkdir(exist_ok=True)
d = pd.read_csv(ROOT / "data/municipal_series.csv", dtype={"mun_code": str}).set_index("mun_code")
P = lambda y: d[f"pop_{y}"]; N = lambda a, b: d[[f"nat_{y}" for y in range(a, b)]].sum(axis=1, min_count=b - a)
a, b = P(2017) / P(2010) - 1, P(2025) / P(2018) - 1
x = pd.DataFrame({"typology": d.typology, "province": d.province, "rev": np.where((a < 0) & (b >= 0), 1., np.where((a < 0) & (b < 0), 0., np.nan)),
                  "migration_1998_2009": (P(2010) - P(1998) - N(1998, 2010)) / P(1998) / 12 * 1000,
                  "migration_2010_2016": (P(2017) - P(2010) - N(2010, 2017)) / P(2010) / 7 * 1000,
                  "natural_2010_2016": N(2010, 2017) / P(2010) / 7 * 1000,
                  "population_2017": P(2017), "men_per_100_women_2017": d.men_2017 / d.women_2017 * 100}).replace([np.inf, -np.inf], np.nan)
x["log_population_2017"] = np.log(x.population_2017); x = x[x.rev.notna() & x.typology.str.startswith("Rural")]
IND = ["migration_1998_2009", "migration_2010_2016", "natural_2010_2016", "population_2017", "men_per_100_women_2017"]
MOD = ["log_population_2017", "natural_2010_2016", "migration_2010_2016", "migration_1998_2009", "men_per_100_women_2017"]

def prob(u, v):
    r = pd.Series(np.r_[u, v]).rank().to_numpy(); n = len(u); return (r[:n].sum() - n * (n + 1) / 2) / (n * len(v))
def fit(X, y):
    X = np.column_stack([np.ones(len(y)), X]); b = np.zeros(X.shape[1])
    for _ in range(100):
        p = 1 / (1 + np.exp(-X @ b)); C = np.linalg.inv((X.T * (p * (1 - p))) @ X); s = C @ (X.T @ (y - p)); b += s
        if abs(s).max() < 1e-9: break
    return b, np.sqrt(np.diag(C))

rng = np.random.default_rng(42); T, M = [], []
for t, z in x.groupby("typology"):
    for v in IND:
        u, w = (z.loc[z.rev == k, v].dropna().to_numpy() for k in (1, 0)); bs = [prob(rng.choice(u, len(u)), rng.choice(w, len(w))) for _ in range(1000)]
        T.append((t, v, len(u), len(w), np.median(u), np.median(w), prob(u, w), *np.percentile(bs, [2.5, 97.5])))
    g = z.dropna(subset=MOD); y = g.rev.to_numpy(); Q = g[MOD].clip(g[MOD].quantile(.005), g[MOD].quantile(.995), axis=1); Z = ((Q - Q.mean()) / Q.std()).to_numpy()
    f = np.random.default_rng(1).permutation(len(y)) % 10; pr = np.zeros(len(y))
    for j in range(10): pr[f == j] = np.column_stack([np.ones((f == j).sum()), Z[f == j]]) @ fit(Z[f != j], y[f != j])[0]
    auc = prob(pr[y == 1], pr[y == 0]); both = pd.crosstab(g.province, y); ok = g.province.isin(both[(both > 0).all(axis=1)].index).to_numpy()
    for name, (be, se), n in (("pooled", fit(Z, y), len(y)), ("province fixed effects", fit(np.column_stack([Z[ok], pd.get_dummies(g.province[ok], drop_first=True).to_numpy(float)]), y[ok]), ok.sum())):
        M += [(t, name, n, v, np.exp(i), np.exp(i - 1.96 * s), np.exp(i + 1.96 * s), auc if name == "pooled" else np.nan) for v, i, s in zip(MOD, be[1:], se[1:])]
A = pd.DataFrame(T, columns=["typology", "indicator", "n_reverters", "n_decline", "median_reverters", "median_decline", "P", "ci_low", "ci_high"]).round(3)
B = pd.DataFrame(M, columns=["typology", "model", "n", "variable", "odds_ratio", "ci_low", "ci_high", "cv_auc"]).round(3)
A.to_csv(OUT / "conditions_before_2018.csv", index=False); B.to_csv(OUT / "conditions_before_2018_models.csv", index=False); print(A.to_string()); print(B.to_string())
