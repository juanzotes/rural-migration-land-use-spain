#!/usr/bin/env python3
"""Profiles: collinearity filter (|Spearman rho| > 0.85), PCA, PERMANOVA, dispersion, robustness and figures.
Usage: python code/02_profiles_pca.py --data DIR --gpkg MUNICIPALITIES.gpkg --out output [--fig-en DIR]
DIR must contain p5a_rural_analysis_dataset.csv (SIDAMUN, not redistributed: see readme.txt).
Comments and output labels are in Spanish. Requires numpy, pandas; geopandas, scipy, matplotlib, pyproj for figures.
"""
import argparse
from itertools import combinations
from pathlib import Path
import numpy as np
import pandas as pd

RHO_MAX, VAR_MIN, NPERM, SEED = 0.85, 0.80, 999, 42
LAYER = "municipios_goerlich_2025"
GROUPS = ["Grows in both", "Reverses in B", "Loses in B", "Structural depopulation"]
G_ES = dict(zip(GROUPS, ["Dinamizadores", "Reversores", "Pérdida en B", "Declive estructural"]))
G_EN = dict(zip(GROUPS, ["Dynamisers", "Reverters", "Loses in B", "Structural decline"]))
COLORS = dict(zip(GROUPS, ["#d7191c", "#fdae61", "#abd9e9", "#2c7bb6"]))
RR, RA = "Rural - Remoto", "Rural - Accesible"
NOCH, STABLE = "No change", 0.5   # sin variación; umbral de estabilidad, % anual (Montalvo et al. 2019)
SUBSETS = {"Rural": None, "RR": RR, "RA": RA}
# clave | ES | EN | bloque | año de referencia (cabecera de SIDAMUN), en el orden de las 44 columnas del CSV
VARS = """women|Mujeres (% población)|Women (% of population)|Demografía|2024
p0_14|Población de 0-14 años (%)|Population aged 0-14 (%)|Demografía|2024
p15_29|Población de 15-29 años (%)|Population aged 15-29 (%)|Demografía|2024
p30_64|Población de 30-64 años (%)|Population aged 30-64 (%)|Demografía|2024
p65|Población de 65 y más años (%)|Population aged 65+ (%)|Demografía|2024
w0_14|Mujeres de 0-14 años (% población)|Women aged 0-14 (% of population)|Demografía|2024
m0_14|Hombres de 0-14 años (% población)|Men aged 0-14 (% of population)|Demografía|2024
w15_29|Mujeres de 15-29 años (% población)|Women aged 15-29 (% of population)|Demografía|2024
m15_29|Hombres de 15-29 años (% población)|Men aged 15-29 (% of population)|Demografía|2024
w30_64|Mujeres de 30-64 años (% población)|Women aged 30-64 (% of population)|Demografía|2024
m30_64|Hombres de 30-64 años (% población)|Men aged 30-64 (% of population)|Demografía|2024
w65|Mujeres de 65 y más años (% población)|Women aged 65+ (% of population)|Demografía|2024
m65|Hombres de 65 y más años (% población)|Men aged 65+ (% of population)|Demografía|2024
meanage|Edad media (años)|Mean age (years)|Demografía|2024
ageing|Índice de envejecimiento (%)|Ageing index (%)|Demografía|2024
depend|Tasa de dependencia (%)|Dependency ratio (%)|Demografía|2024
foreign|Población de nacionalidad extranjera (%)|Foreign nationals (% of population)|Demografía|2024
inc_pc|Renta neta media por persona (€)|Mean net income per person (€)|Economía|2022
inc_hh|Renta neta media por hogar (€)|Mean net income per household (€)|Economía|2022
gini|Índice de Gini (%)|Gini index (%)|Economía|2022
p80p20|Ratio de renta P80/P20|P80/P20 income ratio|Economía|2022
unemp|Tasa de paro (%)|Unemployment rate (%)|Economía|2024
selfemp|Afiliados autónomos (% afiliados)|Self-employed (% of Social Security affiliates)|Economía|2024
permcon|Contratos indefinidos (% contratos)|Permanent contracts (% of contracts)|Economía|2024
firms|Empresas (número)|Firms (number)|Economía|2024
pension|Pensión contributiva media (€)|Mean contributory pension (€)|Economía|2025
bband|Cobertura de banda ancha ≥100 Mbps (proporción)|Broadband coverage ≥100 Mbps (share)|Servicios|2024
clinic|Consultorios de atención primaria (número)|Primary care clinics (number)|Servicios|2025
pharm|Farmacias (número)|Pharmacies (number)|Servicios|2025
presch|Centros de Educación Infantil, 2.º ciclo (número)|Pre-primary schools, 2nd cycle (number)|Servicios|2023
primsch|Centros de Educación Primaria (número)|Primary schools (number)|Servicios|2023
t5k|Tiempo al municipio de ≥5.000 hab. más cercano (min)|Travel time to nearest municipality ≥5,000 inhab. (min)|Servicios|2024
t20k|Tiempo al municipio de ≥20.000 hab. más cercano (min)|Travel time to nearest municipality ≥20,000 inhab. (min)|Servicios|2024
bank|Sucursales bancarias (número)|Bank branches (number)|Servicios|2024
vehic|Vehículos por 100 habitantes|Vehicles per 100 inhabitants|Servicios|2024
nonprim|Viviendas no principales (% viviendas familiares)|Non-primary dwellings (% of family dwellings)|Vivienda|2021
hhsize|Tamaño medio del hogar (personas)|Mean household size (persons)|Vivienda|2021
single|Hogares unipersonales (%)|Single-person households (%)|Vivienda|2021
tourbed|Plazas en viviendas turísticas por 100 hab.|Tourist-dwelling beds per 100 inhabitants|Vivienda|2024
alt|Altitud de la capital municipal (m)|Elevation of municipal seat (m)|Medio físico|n. d.
dens|Densidad de población (hab/km²)|Population density (inhab/km²)|Medio físico|2024
area|Superficie municipal (km²)|Municipal area (km²)|Medio físico|n. d.
forest|Superficie forestal (% municipio)|Forest area (% of municipality)|Medio natural|n. d.
prot|Superficie protegida (% municipio)|Protected area (% of municipality)|Medio natural|n. d."""
META = pd.DataFrame([r.split("|") for r in VARS.split("\n")], columns=["key", "es", "en", "bloque", "ref"]).set_index("key")
ALL44 = list(META.index)
# variables que pueden ser resultado de la propia migración
OUTCOME = [k for k in ALL44[:17] if k != "women"] + ["hhsize", "single"]


def load(data):
    df = pd.read_csv(Path(data) / "p5a_rural_analysis_dataset.csv", sep=";", encoding="utf-8-sig")
    assert len(df.columns[17:]) == 44
    df = df.rename(columns=dict(zip(df.columns[17:], ALL44)))
    # crece: cambio > 0; pierde: cambio < 0; sin cambio en A o en B: grupo aparte, fuera de las comparaciones
    a, b = df.var_acum_pct_A, df.var_acum_pct_B
    df["behavioural_group"] = np.select([(a > 0) & (b > 0), (a < 0) & (b > 0), (a > 0) & (b < 0), (a < 0) & (b < 0)], GROUPS, NOCH)
    return df


def annual(x):
    """Tasa media anual (%) equivalente a un cambio acumulado (%) en siete años."""
    return ((1 + x / 100) ** (1 / 7) - 1) * 100


def stable(d, t=STABLE):
    """Cambio medio anual de hasta ±t % en A o en B."""
    return (annual(d.var_acum_pct_A).abs() <= t) | (annual(d.var_acum_pct_B).abs() <= t)


def filter_collinear(d, keys=ALL44, thr=RHO_MAX):
    """Agrupa las variables enlazadas por |rho| > thr (componentes conexos) y conserva de cada grupo la
    de mayor |rho| medio con el resto, entre las que no tienen ausentes. Empate: la última (Primaria)."""
    rho = d[keys].corr(method="spearman").abs()
    left, kept, log = list(keys), [], []
    while left:
        grp, stack = set(), [left[0]]
        while stack:
            k = stack.pop()
            if k not in grp:
                grp.add(k)
                stack += [j for j in left if j not in grp and rho.loc[k, j] > thr]
        grp = [k for k in keys if k in grp]
        left = [k for k in left if k not in grp]
        if len(grp) == 1:
            kept += grp
            continue
        cand = [k for k in grp if d[k].notna().all()] or grp
        best = max(cand, key=lambda k: (round(rho.loc[k, grp].drop(k).mean(), 6), keys.index(k)))
        kept.append(best)
        log += [dict(eliminada=k, conservada=best, rho=d[[k, best]].corr(method="spearman").iloc[0, 1]) for k in grp if k != best]
    return [k for k in keys if k in kept], pd.DataFrame(log)


def pca(d, keys, k=None):
    """PCA sobre la matriz de correlaciones; ausentes = mediana de columna. CP1 crece con la edad media."""
    X = d[keys].astype(float)
    X = X.fillna(X.median())
    Z = ((X - X.mean()) / X.std(ddof=1)).to_numpy()
    w, U = np.linalg.eigh(np.corrcoef(Z.T))
    o = np.argsort(w)[::-1]
    w, U = np.clip(w[o], 0, None), U[:, o]
    S = Z @ U
    for j in range(len(w)):
        if j == 0:
            s = np.sign(np.corrcoef(S[:, 0], d["meanage"])[0, 1])
        elif j == 1 and "inc_pc" in keys:
            s = np.sign(U[keys.index("inc_pc"), 1])
        elif j == 2 and "forest" in keys:
            s = np.sign(U[keys.index("forest"), 2])
        else:
            s = np.sign(U[np.argmax(abs(U[:, j])), j])
        S[:, j] *= s
        U[:, j] *= s
    cum = np.cumsum(w) / w.sum()
    if k == "kaiser":
        k = int((w > 1).sum())
    return S, U, w, cum, k or int(np.argmax(cum >= VAR_MIN) + 1)


def dummies(g):
    lev, c = np.unique(np.asarray(g), return_inverse=True)
    H = np.zeros((len(c), len(lev)))
    H[np.arange(len(c)), c] = 1
    return H


def permanova(X, g, nperm=NPERM):
    """Euclídeo: sumas de cuadrados directas (equivale a adonis2 con un factor)."""
    X = X - X.mean(0)
    H = dummies(g)
    n, a, N, T = H.sum(0), H.shape[1], len(X), (X ** 2).sum()
    ssa = lambda Y: (((H.T @ Y) ** 2).sum(1) / n).sum()
    A = ssa(X)
    rng = np.random.default_rng(SEED)
    p = (1 + sum(ssa(X[rng.permutation(N)]) >= A - 1e-9 for _ in range(nperm))) / (nperm + 1)
    ms = (T - A) / (N - a)
    return dict(n=N, R2=A / T, F=A / (a - 1) / ms, p=p, omega2=(A - (a - 1) * ms) / (T + ms))


def betadisper(X, g, nperm=NPERM):
    """Distancias a la mediana espacial del grupo (como vegan) y ANOVA con permutación de residuos."""
    g = np.asarray(g)
    d = np.zeros(len(X))
    for lev in np.unique(g):
        Y = X[g == lev]
        m = np.median(Y, 0)
        for _ in range(500):
            r = np.maximum(np.linalg.norm(Y - m, axis=1), 1e-12)
            q = (Y / r[:, None]).sum(0) / (1 / r).sum()
            if np.linalg.norm(q - m) < 1e-9:
                break
            m = q
        d[g == lev] = np.linalg.norm(Y - q, axis=1)
    H = dummies(g)
    n, a, N = H.sum(0), H.shape[1], len(d)

    def F(y):
        y = y - y.mean()
        T, A = (y ** 2).sum(), ((H.T @ y) ** 2 / n).sum()
        return A / (a - 1) / ((T - A) / (N - a)), A / T
    f, eta = F(d)
    res, rng = d - H @ (H.T @ d / n), np.random.default_rng(SEED)
    p = (1 + sum(F(res[rng.permutation(N)])[0] >= f for _ in range(nperm))) / (nperm + 1)
    return d, dict(F=f, p=p, eta2=eta)


def mask(d, t):
    """Municipios comparados: con grupo de trayectoria (sin los que no varían) y, si se pide, de una categoría."""
    m = d.behavioural_group.isin(GROUPS).to_numpy()
    return m if t is None else m & (d.tipo_goerlich == t).to_numpy()


def psup(x, g, a, b):
    """P(CP1 de un municipio del grupo a > CP1 de uno del grupo b)."""
    r = pd.Series(np.r_[x[g == a], x[g == b]]).rank().to_numpy()
    na, nb = (g == a).sum(), (g == b).sum()
    return (r[:na].sum() - na * (na + 1) / 2) / (na * nb)


def analyse(d, out):
    v33, log = filter_collinear(d)
    log.to_csv(out / "p33_filtro.csv", index=False)
    S, U, w, cum, k = pca(d, v33)
    pd.DataFrame(dict(CP=range(1, len(w) + 1), autovalor=w, var=w / w.sum() * 100, acum=cum * 100)).to_csv(out / "p33_varianza.csv", index=False)
    t = META.loc[v33].copy()
    for j in range(3):
        t[f"carga{j+1}"], t[f"r{j+1}"] = U[:, j], U[:, j] * np.sqrt(w[j])
    t["comunalidad"], t["comun3"] = (U[:, :k] ** 2 * w[:k]).sum(1), (U[:, :3] ** 2 * w[:3]).sum(1)
    t.to_csv(out / "p33_cargas.csv")
    sc = d[["Mun_Code", "Mun_Name", "tipo_goerlich", "behavioural_group"]].copy()
    sc[[f"PC{j+1}" for j in range(k)]] = S[:, :k]
    sc.to_csv(out / "p33_puntuaciones.csv", index=False)
    glob, pairs, disp, med = [], [], [], []
    for name, typ in SUBSETS.items():
        m = mask(d, typ)
        X, g = S[m, :k], d.behavioural_group[m].to_numpy()
        dist, b = betadisper(X, g)
        glob.append(dict(ambito=name, **permanova(X, g), **{"disp_" + a: c for a, c in b.items()}))
        for q in GROUPS:
            i = g == q
            disp.append(dict(ambito=name, grupo=G_ES[q], n=i.sum(), mediana=np.median(dist[i]), media=dist[i].mean()))
            med.append(dict(ambito=name, grupo=G_ES[q], n=i.sum(), **{f"CP{j+1}": np.median(X[i, j]) for j in range(3)},
                            CP1_p25=np.percentile(X[i, 0], 25), CP1_p75=np.percentile(X[i, 0], 75)))
        for a, c in combinations(GROUPS, 2):
            i = np.isin(g, [a, c])
            r, bb = permanova(X[i], g[i]), betadisper(X[i], g[i])[1]
            pairs.append(dict(ambito=name, par=f"{G_ES[a]} - {G_ES[c]}", n1=(g == a).sum(), n2=(g == c).sum(), R2=r["R2"], omega2=r["omega2"],
                              F=r["F"], p=r["p"], p_bonf=min(1, 6 * r["p"]), p_disp=bb["p"], eta2_disp=bb["eta2"]))
    for a, b in dict(permanova=glob, pares=pairs, dispersion=disp, medianas=med).items():
        pd.DataFrame(b).to_csv(out / f"p33_{a}.csv", index=False)
    return v33, S, U, w, cum, k


def robustness(d, v33, out):
    greedy = [k for k in ALL44 if k in v33 or k in ("w65", "depend")]
    cases = [("Base: 33 variables", d, v33, None), ("44 variables, sin filtro", d, ALL44, None),
             ("Umbral 0,80", d, filter_collinear(d, thr=.80)[0], None), ("Umbral 0,90", d, filter_collinear(d, thr=.90)[0], None),
             ("35 variables (conserva mujeres 65+ y dependencia)", d, greedy, None),
             ("31 variables (sin mujeres y hombres de 30-64)", d, [k for k in v33 if k not in ("w30_64", "m30_64")], None),
             ("Sin variables resultado de la migración", d, [k for k in v33 if k not in OUTCOME], None),
             ("Sin municipios estables (±0,5 % anual)", d[~stable(d)], v33, None), ("Sin municipios de <100 hab.", d[d.Pop_ref >= 100], v33, None),
             ("Solo municipios con dato completo", d[d[v33].notna().all(axis=1)], v33, None),
             ("3 componentes", d, v33, 3), ("Kaiser (autovalor > 1)", d, v33, "kaiser"), ("33 componentes", d, v33, 33)]
    rows = []
    for name, x, keys, k in cases:
        S, U, w, cum, k = pca(x, keys, k)
        for amb, typ in SUBSETS.items():
            m = mask(x, typ)
            g, c1 = x.behavioural_group[m].to_numpy(), S[m, 0]
            r = permanova(S[m, :k], g)
            md = {G_ES[q]: np.median(c1[g == q]) for q in GROUPS}
            rows.append(dict(caso=name, ambito=amb, n=m.sum(), nvar=len(keys), k=k, acum=cum[k - 1] * 100, cp1=w[0] / w.sum() * 100,
                             r_edad=np.corrcoef(S[:, 0], x.meanage)[0, 1], r_logpob=np.corrcoef(S[:, 0], np.log(x.Pop_ref))[0, 1],
                             R2=r["R2"], F=r["F"], p=r["p"], **md, orden=md["Dinamizadores"] < md["Reversores"] < md["Declive estructural"],
                             P_decl_rev=psup(c1, g, GROUPS[3], GROUPS[1]), P_decl_din=psup(c1, g, GROUPS[3], GROUPS[0]), P_rev_din=psup(c1, g, GROUPS[1], GROUPS[0])))
    pd.DataFrame(rows).to_csv(out / "p33_robustez.csv", index=False)


# ---------------------------------------------------------------- figuras
ARROWS = {  # clave: (ES, EN, desplazamiento de la etiqueta en puntos, alineación)
    "meanage": ("Edad media", "Mean age", (10, -3), "left"),
    "nonprim": ("", "", (0, 0), "left"),
    "single": ("Hogares unipersonales y\nvivienda no principal", "Single-person households,\nnon-primary dwellings", (4, 11), "left"),
    "hhsize": ("Tamaño del hogar", "Household size", (-5, 0), "right"),
    "p15_29": ("15-29 años", "Aged 15-29", (-5, 0), "right"),
    "primsch": ("Centros de Primaria", "Primary schools", (-5, 0), "right"),
    "pharm": ("Farmacias", "Pharmacies", (0, -8), "center"),
    "inc_pc": ("Renta por persona", "Income per person", (0, 8), "center"),
    "forest": ("Superficie forestal", "Forest area", (4, -11), "left"),
    "prot": ("Superficie protegida", "Protected area", (1, -20), "left"),
}


def figures(d, S, U, w, gpkg, dirs):
    import geopandas as gpd
    import matplotlib as mpl
    mpl.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.font_manager
    import matplotlib.patheffects as pe
    from matplotlib.lines import Line2D
    from matplotlib.patches import Ellipse, Patch
    from matplotlib.ticker import FuncFormatter
    from scipy.stats import gaussian_kde
    have = {x.name for x in mpl.font_manager.fontManager.ttflist}
    mpl.rcParams.update({"font.family": next(x for x in ("Arial", "Liberation Sans", "DejaVu Sans") if x in have), "font.size": 9, "axes.labelsize": 9.5, "axes.linewidth": .6,
                         "xtick.labelsize": 9, "ytick.labelsize": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.unicode_minus": True})
    cm, g, pct = 1 / 2.54, d.behavioural_group.to_numpy(), w / w.sum() * 100
    keys = d.attrs["v33"]
    ink, halo = "#222222", [pe.withStroke(linewidth=2.6, foreground="white")]
    casing = lambda lw: [pe.Stroke(linewidth=lw + 1, foreground="#444444"), pe.Normal()]
    mun = gpd.read_file(gpkg, layer=LAYER).to_crs(25830)
    mun["Mun_Code"] = mun.Mun_Code.astype(int)
    mun = mun.merge(pd.DataFrame(dict(Mun_Code=d.Mun_Code, z1=S[:, 0] / S[:, 0].std(ddof=1), z2=S[:, 1] / S[:, 1].std(ddof=1))), on="Mun_Code", how="left")
    mun["pv"] = mun.Mun_Code // 1000
    prov = mun.assign(geometry=mun.buffer(50)).dissolve("pv")

    for lang, folder in dirs.items():
        es = lang == "es"
        folder = Path(folder)
        dec = lambda s: s.replace(".", ",") if es else s
        num = FuncFormatter(lambda v, _: dec(f"{v:g}").replace("-", "−"))
        names, pc = (G_ES if es else G_EN), ("CP" if es else "PC")
        lab = lambda j: f"{pc}{j} ({dec(f'{pct[j-1]:.1f}')}" + (" % de la varianza)" if es else "% of variance)")
        panels = [(RR, "Rural-Remoto" if es else "Rural-Remote"), (RA, "Rural-Accesible" if es else "Rural-Accessible")]
        diamonds = [Line2D([], [], marker="D", ls="", ms=8, mfc=COLORS[q], mec=ink, mew=.9, label=names[q]) for q in GROUPS]
        save = lambda f, n: (f.savefig(folder / n, dpi=300, facecolor="white"), plt.close(f))

        # fig. 8: biplot
        f, ax = plt.subplots(figsize=(16 * cm, 12.6 * cm))
        f.subplots_adjust(left=.085, right=.985, top=.985, bottom=.185)
        o = np.random.default_rng(SEED).permutation(len(d))
        ax.scatter(S[o, 0], S[o, 1], s=3.5, c=[COLORS.get(q, "#9a9a9a") for q in g[o]], alpha=.38, lw=0, rasterized=True)
        ax.axhline(0, c="#999999", lw=.5); ax.axvline(0, c="#999999", lw=.5)
        sc = 15.0
        for key, (tes, ten, (dx, dy), ha) in ARROWS.items():
            x, y = U[keys.index(key), :2] * sc
            ax.annotate("", (x, y), (0, 0), arrowprops=dict(arrowstyle="-|>", lw=1.1, color=ink, shrinkA=0, shrinkB=0, mutation_scale=8), zorder=4)
            ax.annotate(tes if es else ten, (x, y), (dx, dy), textcoords="offset points", ha=ha, va="center", fontsize=9, color=ink, path_effects=halo, zorder=6)
        for q in GROUPS:
            ax.scatter(np.median(S[g == q, 0]), np.median(S[g == q, 1]), marker="D", s=120, c=COLORS[q], edgecolors="white", linewidths=3.2, zorder=7)
            ax.scatter(np.median(S[g == q, 0]), np.median(S[g == q, 1]), marker="D", s=120, c=COLORS[q], edgecolors=ink, linewidths=1.3, zorder=8)
        ax.set(xlim=(-9.2, 9.8), ylim=(-6.8, 6.8), xticks=range(-8, 9, 2), xlabel=lab(1), ylabel=lab(2))
        ax.xaxis.set_major_formatter(num); ax.yaxis.set_major_formatter(num)
        f.legend(handles=diamonds, loc="lower center", ncol=4, frameon=False, fontsize=9.5, handletextpad=.3)
        n_out = int(((S[:, 0] < -9.2) | (S[:, 0] > 9.8) | (abs(S[:, 1]) > 6.8)).sum())
        save(f, "fig08_biplot_PCA.png")

        # fig. 9: densidad kernel de CP1 (ancho de banda de Scott)
        f, axs = plt.subplots(2, 1, figsize=(16 * cm, 12.4 * cm), sharex=True, sharey=True)
        f.subplots_adjust(left=.1, right=.985, top=.945, bottom=.2, hspace=.26)
        xs = np.linspace(-9, 9, 500)
        for ax, (typ, tt) in zip(axs, panels):
            m = mask(d, typ)
            for q in GROUPS:
                x = S[m & (g == q), 0]
                y = gaussian_kde(x)(xs)
                ax.fill_between(xs, y, color=COLORS[q], alpha=.16, lw=0)
                ax.plot(xs, y, color=COLORS[q], lw=1.6, path_effects=casing(1.6))
                md = np.median(x)
                ax.plot([md, md], [0, .262], color=COLORS[q], lw=1.3, ls=(0, (4, 1.6)), path_effects=casing(1.3), zorder=5)
                ax.scatter(md, .262, marker="D", s=42, c=COLORS[q], edgecolors=ink, linewidths=.9, zorder=6, clip_on=False)
            ax.set_title(f"{tt} (n = {f'{m.sum():,}'.replace(',', '.' if es else ',')})", loc="left", fontsize=9.5, fontweight="bold")
            ax.set(ylim=(0, .272), xlim=(-9, 9))
            ax.yaxis.set_major_formatter(num); ax.xaxis.set_major_formatter(num)
        axs[1].set_xlabel("Puntuación en CP1 (valores altos: más envejecido y pequeño)" if es
                          else "PC1 score (high values: older and smaller)")
        f.supylabel("Densidad" if es else "Density", fontsize=9.5, x=.005)
        f.legend(handles=diamonds, loc="lower center", ncol=4, frameon=False, fontsize=9.5, handletextpad=.3)
        save(f, "fig09_densidad_PC1.png")

        # fig. 10: medianas y elipses normales del 68 %
        f, axs = plt.subplots(1, 2, figsize=(16 * cm, 9 * cm), sharex=True, sharey=True)
        f.subplots_adjust(left=.085, right=.985, top=.93, bottom=.25, wspace=.06)
        r68 = np.sqrt(-2 * np.log(1 - .68))
        for ax, (typ, tt) in zip(axs, panels):
            m = mask(d, typ)
            ax.axhline(0, c="#999999", lw=.5); ax.axvline(0, c="#999999", lw=.5)
            for q in GROUPS:
                X = S[m & (g == q)][:, :2]
                l, V = np.linalg.eigh(np.cov(X.T))
                kw = dict(xy=X.mean(0), width=2 * r68 * np.sqrt(l[1]), height=2 * r68 * np.sqrt(l[0]), angle=np.degrees(np.arctan2(V[1, 1], V[0, 1])))
                ax.add_patch(Ellipse(**kw, fc=COLORS[q], alpha=.10, lw=0))
                e = ax.add_patch(Ellipse(**kw, fc="none", ec=COLORS[q], lw=1.6))
                e.set_path_effects(casing(1.6))
                ax.scatter(*np.median(X, 0), marker="D", s=80, c=COLORS[q], edgecolors=ink, linewidths=1.2, zorder=6)
            ax.set_title(f"{tt} (n = {f'{m.sum():,}'.replace(',', '.' if es else ',')})", loc="left", fontsize=9.5, fontweight="bold")
            ax.set(xlim=(-7, 7), ylim=(-4.4, 4.4), xlabel=lab(1))
            ax.xaxis.set_major_formatter(num); ax.yaxis.set_major_formatter(num)
        axs[0].set_ylabel(lab(2))
        f.legend(handles=diamonds, loc="lower center", ncol=4, frameon=False, fontsize=9.5, handletextpad=.3)
        save(f, "fig10_centroides_PCA.png")

        # fig. 11: mapa con la maquetación de los mapas de QGIS (marco, retícula, recuadro de Canarias, norte, escala)
        div, grey, br = ["#3b73b0", "#92c5de", "#ffffbf", "#fc8d59", "#d73027"], "#e8e8e8", [-1.5, -.5, .5, 1.5]
        have2 = {x.name for x in mpl.font_manager.fontManager.ttflist}
        ff = next(x for x in ("Segoe UI", "Selawik", "Open Sans", "DejaVu Sans") if x in have2)
        W, H = 1000., 517.   # unidades de lienzo, misma proporción que las figuras 4 y 7
        f = plt.figure(figsize=(18 * cm, 18 * cm * H / W)); bg = f.add_axes([0, 0, 1, 1]); bg.set(xlim=(0, W), ylim=(H, 0)); bg.axis("off")
        T = lambda x, y, s, z, ax=bg, **k: ax.text(x, y, s, fontsize=z, family=ff, zorder=20, **{**dict(ha="left", va="center", color="black"), **k})
        fx0, fx1, fy0, fy1 = 24, 976, 6, 495
        bg.add_patch(plt.Rectangle((fx0, fy0), fx1 - fx0, fy1 - fy0, fc="none", ec="black", lw=.7, zorder=9))
        from pyproj import Transformer
        tr = Transformer.from_crs(4258, 25830, always_xy=True)
        pen, can = ~mun.pv.isin([35, 38, 51, 52]), mun.pv.isin([35, 38])
        x0, y0, x1, y1 = mun[pen].total_bounds
        k = 452. / (x1 - x0)
        for i in (0, 1):
            cls = pd.Series(np.digitize(mun[f"z{i+1}"], br), index=mun.index).where(mun[f"z{i+1}"].notna())
            ox, oy = (36, 512)[i], 34
            a = f.add_axes([ox / W, 1 - (oy + (y1 - y0) * k) / H, (x1 - x0) * k / W, (y1 - y0) * k / H]); a.set(xlim=(x0, x1), ylim=(y0, y1))
            cx = (27, 761)[i]
            bg.add_patch(plt.Rectangle((cx, 407), 211, 84, fc="white", ec="black", lw=.45, zorder=3))
            b0 = mun[can].total_bounds; kc = min(195 / (b0[2] - b0[0]), 72 / (b0[3] - b0[1])); wc, hc = (b0[2] - b0[0]) * kc, (b0[3] - b0[1]) * kc
            b = f.add_axes([(cx + 105.5 - wc / 2) / W, 1 - (449 + hc / 2) / H, wc / W, hc / H]); b.set(xlim=(b0[0], b0[2]), ylim=(b0[1], b0[3]))
            for ax, sel, isl in ((a, pen, False), (b, can, True)):
                x = mun[sel]
                x[cls[x.index].isna()].plot(ax=ax, color=grey, edgecolor="#8a8a8a", lw=.06)
                for c in range(5):
                    y = x[cls[x.index] == c]
                    if len(y): y.plot(ax=ax, color=div[c], edgecolor="#555555", lw=.06)
                pr = prov[prov.index.isin([35, 38])] if isl else prov[~prov.index.isin([35, 38, 51, 52])]
                pr.boundary.plot(ax=ax, color="#232323", lw=.45)
                ax.axis("off"); ax.set_aspect("auto"); ax.patch.set_alpha(0)
                ax.set(xlim=(x0, x1) if not isl else (b0[0], b0[2]), ylim=(y0, y1) if not isl else (b0[1], b0[3]))
            T(ox + 215, 26, lab(i + 1), 8, ha="center")
            for lon, tx in ((-7, "7°0′O" if es else "7°0′W"), (0, "0°0′")):
                X = ox + (tr.transform(lon, 36.0)[0] - x0) * k
                bg.plot([X, X], [fy1, fy1 + 7], c="black", lw=.7); T(X, 509, tx, 7, ha="center", color="#333333")
            for lat in (42, 37):
                Y = oy + (y1 - tr.transform((-7.5, 1.5)[i], lat)[1]) * k; e = (fx0, fx1)[i]; q = (-7, 7)[i]
                bg.plot([e, e + q], [Y, Y], c="black", lw=.7); T(e + q * 2.1, Y, f"{lat}°0′N", 7, ha="center", rotation=90, color="#333333")
        bg.add_patch(plt.Polygon([(500, 17), (509, 40), (500, 32), (491, 40)], fc="white", ec="black", lw=.9)); bg.add_patch(plt.Polygon([(500, 17), (500, 32), (491, 40)], fc="#d0d0d0", ec="none"))
        # escala, a la izquierda del recuadro derecho
        sx, sy = 780, 397; km = k * 1000
        bg.plot([sx, sx, sx + 400 * km, sx + 400 * km], [sy - 9, sy, sy, sy - 9], c="black", lw=.7); bg.plot([sx + 200 * km] * 2, [sy - 9, sy], c="black", lw=.7)
        for v, tx in ((0, "0"), (200, "200"), (400, "400 km")): T(sx + v * km, sy - 21, tx, 6.4, ha="center")
        sd = "DT" if es else "SD"
        T(450, 297, "Simbología:" if es else "Symbology:", 8.4, ha="center")
        T(350, 322, "Puntuación (desv. típicas)" if es else "Score (std. deviations)", 7.4)
        labs = [dec(z) for z in ("< -1.5", "-1.5 - -0.5", "-0.5 - 0.5", "0.5 - 1.5", "> 1.5")] + ["No rural o sin grupo" if es else "Not rural or no group"]
        for j, (c, z) in enumerate(zip(div + [grey], labs)):
            bg.add_patch(plt.Rectangle((350, 335 + j * 19), 23, 12.5, fc=c, ec="#777777", lw=.3, zorder=20)); T(380, 341.5 + j * 19, z, 7)
        cr = (["SRC: ETRS89 / UTM zona 30N (EPSG:25830)", "Fuente de datos: SIDAMUN; INE"] if es else ["CRS: ETRS89 / UTM zone 30N (EPSG:25830)", "Data Source: SIDAMUN; INE"])
        for j, z in enumerate(cr): T(500, 469 + j * 13, z, 5.8, ha="center", color="#7f7f7f")
        save(f, "fig11_mapa_PC1_PC2.png")
        print(lang, "figuras en", folder, "| municipios fuera del encuadre del biplot:", n_out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for a in ("--data", "--gpkg", "--out"):
        ap.add_argument(a, required=True)
    ap.add_argument("--fig-es"); ap.add_argument("--fig-en")
    ap.add_argument("--solo-figuras", action="store_true")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    d = load(a.data)
    if a.solo_figuras:
        v33 = filter_collinear(d)[0]
        S, U, w, cum, k = pca(d, v33)
    else:
        v33, S, U, w, cum, k = analyse(d, out)
        robustness(d, v33, out)
    print(len(v33), "variables;", k, "componentes;", round(cum[k - 1] * 100, 1), "% de la varianza")
    dirs = {l: p for l, p in (("es", a.fig_es), ("en", a.fig_en)) if p}
    if dirs:
        d.attrs["v33"] = v33
        figures(d, S, U, w, a.gpkg, dirs)
