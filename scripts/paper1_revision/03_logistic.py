"""Logistic models M1-M4 (Table A3): each growing group against structural decline.
Usage: python code/03_logistic.py --data DIR     (same DIR as 02_profiles_pca.py; writes output/logistic.csv)
logistic_stable.csv repeats the models without municipalities whose mean annual change was within 0.5% in A or B.
Predictors are standardised within each sample; complete cases on the 44 candidates. M2 and M4 use Firth's penalty.
"""
import argparse
from pathlib import Path
import numpy as np, pandas as pd
import importlib
pca = importlib.import_module("02_profiles_pca")

RR, RA = "Rural - Remoto", "Rural - Accesible"
MODELS = {"M1": (RR, "Reverses in B", False), "M2": (RR, "Grows in both", True), "M3": (RA, "Reverses in B", False), "M4": (RA, "Grows in both", True)}
KEPT = {'M1': ['foreign', 'w65', 'hhsize', 'single', 'inc_hh', 'meanage', 'bank', 't20k', 'vehic', 'prot', 't5k', 'area', 'unemp', 'w0_14', 'nonprim'], 'M2': ['bank', 't5k', 'foreign', 'forest', 'hhsize', 'inc_pc', 'unemp', 'area', 'clinic', 'w30_64', 'meanage'], 'M3': ['meanage', 'foreign', 'inc_pc', 'nonprim', 'hhsize', 'p15_29', 'area', 't20k', 'unemp', 'bank', 'w30_64', 'presch', 'permcon'], 'M4': ['meanage', 'inc_pc', 'p15_29', 'hhsize', 't20k', 'foreign', 'unemp', 'bank', 't5k', 'pension', 'forest']}


def fit(X, y, firth, it=200):
    X = np.column_stack([np.ones(len(y)), X]); b = np.zeros(X.shape[1])
    for _ in range(it):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30))); w = p * (1 - p); C = np.linalg.pinv((X.T * w) @ X); r = y - p
        if firth: r = r + np.einsum("ij,jk,ik->i", X, C, X) * w * (.5 - p)
        s = C @ (X.T @ r); s *= min(1, 3 / max(abs(s).max(), 1e-9)); b = b + s
        if abs(s).max() < 1e-8: break
    e = X @ b; p = 1 / (1 + np.exp(-e)); w = p * (1 - p); V = np.linalg.pinv((X.T * w) @ X)
    if firth: V = np.linalg.pinv((X.T * (w * (1 + np.einsum("ij,jk,ik->i", X, V, X) * w))) @ X)  # augmented data, as R logistf
    se = np.sqrt(np.diag(V))
    ll = (y * e - np.logaddexp(0, e)).sum(); y0 = y.mean(); l0 = (y * np.log(y0) + (1 - y) * np.log(1 - y0)).sum()
    r = pd.Series(p).rank().to_numpy(); n1 = y.sum(); auc = (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(y) - n1))
    return b[1:], se[1:], 1 - ll / l0, auc


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--data", required=True); a = a.parse_args()
    base = pca.load(a.data); base = base[base[pca.ALL44].notna().all(axis=1)]
    out = Path(__file__).resolve().parent.parent / "output"; out.mkdir(exist_ok=True)
    for name, d in (("logistic", base), ("logistic_stable", base[~pca.stable(base)])):
        rows, fits = [], []; print(name)
        for m, (t, g, firth) in MODELS.items():
            x = d[(d.tipo_goerlich == t) & d.behavioural_group.isin([g, "Structural depopulation"])]; y = (x.behavioural_group == g).to_numpy(float); v = KEPT[m]
            b, se, r2, auc = fit(((x[v] - x[v].mean()) / x[v].std(ddof=1)).to_numpy(), y, firth); fits.append((m, len(y), int(y.sum()), auc, r2)); print(*fits[-1])
            rows += [(m, pca.META.en[k], np.exp(i), np.exp(i - 1.96 * j), np.exp(i + 1.96 * j)) for k, i, j in zip(v, b, se)]
        pd.DataFrame(rows, columns=["model", "variable", "odds_ratio", "ci_low", "ci_high"]).round(3).to_csv(out / f"{name}.csv", index=False)
        pd.DataFrame(fits, columns=["model", "n", "growing", "auc", "mcfadden_r2"]).round(4).to_csv(out / f"{name}_fit.csv", index=False)
