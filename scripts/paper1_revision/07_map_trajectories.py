"""Figure 6: trajectories of rural municipalities.
Usage: python code/07_map_trajectories.py --gpkg MUNICIPALITIES.gpkg [--fig-es DIR] [--fig-en DIR]   (after script 01)
Layout follows the authors' QGIS maps. Font: Segoe UI or Selawik (same metrics).
"""
import argparse
from pathlib import Path
import geopandas as gpd, matplotlib as mpl, numpy as np, pandas as pd
mpl.use("Agg")
import matplotlib.pyplot as plt, matplotlib.font_manager as fm
ap = argparse.ArgumentParser(); ap.add_argument("--gpkg", required=True); ap.add_argument("--fig-es"); ap.add_argument("--fig-en"); ap.add_argument("--font"); a = ap.parse_args()
if a.font: fm.fontManager.addfont(a.font)
have = {f.name for f in fm.fontManager.ttflist}; FF = next(f for f in ("Segoe UI", "Selawik", "Open Sans", "DejaVu Sans") if f in have)
ROOT = Path(__file__).resolve().parent.parent
r = pd.read_csv(ROOT / "output/municipal_results.csv", dtype={"mun_code": str}); r["mun_code"] = r.mun_code.str.zfill(5)
m = gpd.read_file(a.gpkg, layer="municipios_goerlich_2025"); m["mun_code"] = m.Mun_Code.astype(str).str.zfill(5)
m = m[["mun_code", "geometry"]].merge(r[["mun_code", "typology", "group"]], on="mun_code", how="left"); m["pv"] = m.mun_code.str[:2]
m["g"] = m.group.where(m.typology.fillna("").str.startswith("Rural")); print(m.g.value_counts(dropna=False).to_dict(), FF)
COL = {"Dynamiser": "#d7191c", "Reverter": "#fdae61", "Structural decline": "#969696", "Loses in B": "#c4c4c4", "No change": "#ffffbf", None: "#e8e8e8"}
W, H = 1937., 1289.
TX = {"en": dict(s="Symbology:", t="Rural Demographic Dynamics", rows=[("Dynamiser", "Dynamisers", "(A↑ B↑)"), ("Reverter", "Reverters", "(A↓ B↑)"), ("Structural decline", "Structural decline", "(A↓ B↓)"), ("Loses in B", "Loses in B", "(A↑ B↓)"),
             ("No change", "No change", "(0% in A or B)"), (None, "Urban and Intermediate", "Municipalities")], c=["CRS: ETRS89 / UTM zone 30N (EPSG:25830)", "Canary Islands: REGCAN95 / UTM zone 28N (EPSG:4083)"], w="W"),
      "es": dict(s="Simbología:", t="Dinámica Demográfica Rural", rows=[("Dynamiser", "Dinamizadores", "(A↑ B↑)"), ("Reverter", "Reversores", "(A↓ B↑)"), ("Structural decline", "Declive estructural", "(A↓ B↓)"), ("Loses in B", "Pérdida en B", "(A↑ B↓)"),
             ("No change", "Sin variación", "(0 % en A o en B)"), (None, "Municipios Urbanos e", "Intermedios")], c=["SRC: ETRS89 / UTM zona 30N (EPSG:25830)", "Islas Canarias: REGCAN95 / UTM zona 28N (EPSG:4083)"], w="O")}
pen, can = m[~m.pv.isin(["35", "38"])].to_crs(25830), m[m.pv.isin(["35", "38"])].to_crs(4083)
def diss(x):
    """Province borders; holes that hold no other municipality (land without municipal assignment) are not outlined."""
    from shapely.geometry import MultiPolygon, Polygon
    g = x.assign(geometry=x.buffer(150)).dissolve("pv").buffer(-150)
    pts = gpd.GeoSeries(x.representative_point(), crs=x.crs)
    clean = lambda p: Polygon(p.exterior, [h for h in p.interiors if len(pts.sindex.query(Polygon(h), predicate="contains"))])
    return g.map(lambda p: MultiPolygon([clean(q) for q in getattr(p, "geoms", [p])])).boundary
PB, CB = diss(pen), diss(can)
mb = pen[~pen.pv.isin(["51", "52"])].total_bounds; K = (1842 - 407) / (mb[2] - mb[0])   # píxeles por metro en el original
for lang, folder in (("es", a.fig_es), ("en", a.fig_en)):
    if not folder: continue
    t = TX[lang]; f = plt.figure(figsize=(W / 150, H / 150)); pt = 72 / 150     # 1 unidad = 1 px a 150 ppp
    bg = f.add_axes([0, 0, 1, 1]); bg.set(xlim=(0, W), ylim=(H, 0)); bg.axis("off")
    T = lambda x, y, s, px, **k: top.text(x, y, s, fontsize=px * pt, family=[FF, "DejaVu Sans"], **{**dict(ha="left", va="center", color="black"), **k})
    box = lambda ax, x0, y0, x1, y1, lw, z, fc="none": ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fc=fc, ec="black", lw=lw * pt, zorder=z))
    box(bg, 28, 231, 621, 914, 1.6, 1, "white"); box(bg, 28, 963, 621, 1196, 1.6, 1, "white")
    def draw(x, pb, X, Y, b, k):
        ax = f.add_axes([X / W, 1 - (Y + (b[3] - b[1]) * k) / H, (b[2] - b[0]) * k / W, (b[3] - b[1]) * k / H]); ax.axis("off"); ax.patch.set_alpha(0)
        for g, c in COL.items():
            y = x[x.g.isna()] if g is None else x[x.g == g]
            if len(y): y.plot(ax=ax, color=c, edgecolor="#6e6e6e", lw=.55 * pt)
        pb.plot(ax=ax, color="black", lw=2.2 * pt); ax.set_aspect("auto"); ax.set(xlim=(b[0], b[2]), ylim=(b[1], b[3]))
    b = pen.total_bounds; draw(pen, PB, 407 - (mb[0] - b[0]) * K, 18 - (b[3] - mb[3]) * K, b, K)
    b = can.total_bounds; k = 212 / (b[3] - b[1]); draw(can, CB, 58, 974, b, k)
    top = f.add_axes([0, 0, 1, 1]); top.set(xlim=(0, W), ylim=(H, 0)); top.axis("off"); top.patch.set_alpha(0)
    box(top, 10, 12, 1880, 1231, 3, 5)
    T(47, 276, t["s"], 47); T(47, 344, t["t"], 42)
    for i, (g, u, v) in enumerate(t["rows"]):
        y = 396 + i * 87; top.add_patch(plt.Rectangle((46, y - 14), 65, 37, fc=COL[g], ec="#777777", lw=.8 * pt)); T(131, y, u, 35.5); T(131, y + 41, v, 35.5)
    for y, s in zip((1152, 1187), t["c"]): T(1857, y, s, 26.5, ha="right", color="#7f7f7f")
    x0, x1 = 674, 674 + 400e3 * K; top.plot([x0, x0, x1, x1], [1114, 1143, 1143, 1114], c="black", lw=2.6 * pt); top.plot([(x0 + x1) / 2] * 2, [1114, 1143], c="black", lw=2.6 * pt)
    for x, s in ((x0, "0"), ((x0 + x1) / 2, "200")): T(x, 1078, s, 32, ha="center")
    T(x1 + 23, 1078, "400 km", 32, ha="center")
    top.add_patch(plt.Polygon([(1789, 34), (1814, 97), (1789, 79), (1764, 97)], fc="white", ec="black", lw=2.2 * pt)); top.add_patch(plt.Polygon([(1789, 38), (1789, 78), (1768, 92)], fc="#d0d0d0", ec="none"))
    for x, s in ((596, f"7°0′{t['w']}"), (1398, "0°0′")): top.plot([x, x], [1231, 1251], c="black", lw=2.6 * pt); T(x, 1272, s, 32, ha="center", color="#333333")
    for y, s in ((243, "42°0′N"), (947, "37°0′N")): top.plot([1880, 1897], [y, y], c="black", lw=2.6 * pt); T(1918, y, s, 32, ha="center", rotation=90, color="#333333")
    f.savefig(Path(folder) / "fig06_dinamica_rural.png", dpi=300, facecolor="white"); plt.close(f)
