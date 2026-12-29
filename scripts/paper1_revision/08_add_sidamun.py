"""Adds the SIDAMUN block (MITERD, file received in February 2026) to the municipal dataset and writes the two CSV files.
Usage: python code/08_add_sidamun.py --base DATASET.csv --sidamun SIDAMUN_MITERD.xlsx --out DIR
DATASET.csv: international CSV (if it already has SIDAMUN columns, they are replaced).
Rules: text variables (yes/no, categories, names) are kept as supplied; in numeric variables '*' (not available) and
censored values ('<5', '>=1', '>=2') are left empty; nothing is imputed. Left out: 7 identifiers that repeat the first
columns, and 4 columns on people born in the same region that are empty at source.
"""
import argparse, re
from pathlib import Path
import numpy as np, pandas as pd

NAME = "Zotes_2026_Spain_Municipal_Demographic_Socioeconomic_v2"
REPEATED = {"CMUN", "Nombre de municipio", "CPRO", "PROVINCIA", "CPRO PROVINCIA", "CCCAA", "CCAA"}
EMPTY = re.compile(r"Nacidos en España en la misma CCAA( y misma provincia)?( \(% hab\. s/ total\))?")
SELECTED = """
DEMOGRAFIA__POBLACIÓN POR SEXO__Mujeres (% hab. s/ total)
DEMOGRAFIA__Pct_0_14
DEMOGRAFIA__Pct_15_29
DEMOGRAFIA__Pct_30_64
DEMOGRAFIA__Pct_65_plus
DEMOGRAFIA__Pct_Mujeres_0_14
DEMOGRAFIA__Pct_Hombres_0_14
DEMOGRAFIA__Pct_Mujeres_15_29
DEMOGRAFIA__Pct_Hombres_15_29
DEMOGRAFIA__Pct_Mujeres_30_64
DEMOGRAFIA__Pct_Hombres_30_64
DEMOGRAFIA__Pct_Mujeres_65_plus
DEMOGRAFIA__Pct_Hombres_65_plus
DEMOGRAFIA__EDAD MEDIA__Edad media población
DEMOGRAFIA__RATIOS__Índice envejecimiento (%)
DEMOGRAFIA__RATIOS__Tasa dependencia (%)
DEMOGRAFIA__NACIONALIDAD__Población Nacionalidad Extranjera (% hab. s/ total)
ECONOMIA__RENTAS__Renta neta media por persona
ECONOMIA__RENTAS__Renta neta media por hogar
ECONOMIA__RENTAS__DESIGUALDAD__Índice de Gini (%)
ECONOMIA__RENTAS__DESIGUALDAD__Distribución de la renta P80/P20
ECONOMIA__PARADOS__POR SEXO__Tasa de paro
ECONOMIA__AFILIADOS__POR SECTOR__Afiliados Régimen Especial (R. E.) T. Autónomos (% s/ Total)
ECONOMIA__CONTRATOS__POR DURACIÓN__Contratos indefinidos (% s/ Total)
ECONOMIA__EMPRESAS__Total Empresas
ECONOMIA__PENSIONES CONTRIBUTIVAS__Pensión Contributiva Media
SERVICIOS__INTERNET__Porcentaje cobertura ≥ 100 Mbps (condiciones máxima demanda)
SERVICIOS__CENTROS SANITARIOS__Consultorio de atención primaria (número)
SERVICIOS__ESTABLECIMIENTOS SANITARIOS__Oficina de farmacia (número)
SERVICIOS__CENTROS DE EDUCACIÓN__Nº centros de Educación Infantil Segundo Ciclo
SERVICIOS__CENTROS DE EDUCACIÓN__Nº centros de Educación Primaria
SERVICIOS__DISTANCIAS A LOS SERVICIOS MÁS CERCANOS__Tiempo municipio 5.000 hab. o más, más cercano (minutos)
SERVICIOS__DISTANCIAS A LOS SERVICIOS MÁS CERCANOS__Tiempo municipio 20.000 hab. o más, más cercano (minutos)
SERVICIOS__OTROS SERVICIOS__SUCURSAL BANCARIA__Sucursal bancaria (número)
SERVICIOS__TRANSPORTE__Parque de vehículos x c/ 100 hab.
VIVIENDA__TIPOS DE VIVIENDAS (familiares)__Viviendas no principales (% s/ total)
VIVIENDA__HOGAR__Tamaño medio del hogar
VIVIENDA__HOGAR__Hogares unipersonales (% s/ total)
VIVIENDA__VIVIENDAS TURÍSTICAS__Plazas turísticas x c/ 100 hab.
MEDIO FÍSICO__Altitud capital (m)
MEDIO FÍSICO__Densidad (hab/km2)
MEDIO FÍSICO__Superficie (km2)
MEDIOAMBIENTE__CAPITAL NATURAL__FORESTAL__Superficie forestal (% s/ total)
MEDIOAMBIENTE__CAPITAL NATURAL__ESPACIOS PROTEGIDOS__Superficie protegida (% s/ total)
"""
clean = lambda s: re.sub(r"\s*\n\s*", " ", str(s)).strip()


def read_sidamun(path):
    x = pd.read_excel(path, header=None, dtype=object)
    h, body = x.iloc[:6], x.iloc[6:]
    code = body[1].astype(str).str.zfill(5)
    data, info, top, sub, subsub = {}, [], None, None, None
    for j in x.columns:
        a, b, c = h.iloc[0, j], h.iloc[1, j], h.iloc[2, j]
        if pd.notna(a): top, sub, subsub = clean(a), None, None
        if pd.notna(b): sub, subsub = clean(b), None
        if pd.notna(c): subsub = clean(c)
        v = clean(h.iloc[3, j])
        if v == "CMUNXL" or (top == "GENERAL" and v in REPEATED) or EMPTY.fullmatch(v): continue
        s = body[j].map(lambda t: t.strip() if isinstance(t, str) else t)
        n = pd.to_numeric(s, errors="coerce")
        numeric = n.notna().any()
        hidden = int((s.notna() & n.isna()).sum()) if numeric else 0
        s = n if numeric else s.where(s.notna() & (s != "*"))
        ref = h.iloc[5, j]
        ref = "" if pd.isna(ref) else str(ref).replace(" 00:00:00", "").strip()
        src = "" if pd.isna(h.iloc[4, j]) else clean(h.iloc[4, j])
        data[j] = s.to_numpy()
        info.append(dict(pos=j, block=top, group=" / ".join(q for q in (sub, subsub) if q), variable=v, source=src, reference_date=ref,
                         type="number" if numeric else "text", valid=int(s.notna().sum()), not_available_or_censored=hidden))
    d = pd.DataFrame(data); d.index = code.to_numpy()
    return d, pd.DataFrame(info)


AGES = {"0_14": ["De 0 a 4", "De 5 a 9", "De 10 a 14"], "15_29": ["De 15 a 19", "De 20 a 24", "De 25 a 29"],
        "30_64": ["De 30 a 34", "De 35 a 39", "De 40 a 44", "De 45 a 49", "De 50 a 54", "De 55 a 59", "De 60 a 64"],
        "65_plus": ["De 65 a 69", "De 70 a 74", "De 75 a 79", "De 80 a 84", "De 85 a 89", "De 90 y"]}


def age_groups(d):
    """Broad age groups as % of the total population. The source gives the pyramid as % of men and % of women."""
    out = {}
    for g, bands in AGES.items():
        part = {}
        for sex in ("Mujeres", "Hombres"):
            cols = [c for c in d if "__PIRÁMIDE DE POBLACIÓN__" in c and f"__{sex} " in c and any(f"__{b} " in c for b in bands)]
            assert len(cols) == len(bands), (g, sex, cols)
            share = d[f"DEMOGRAFIA__POBLACIÓN POR SEXO__{sex} (% hab. s/ total)"].astype(float)
            part[sex] = d[cols].astype(float).sum(axis=1) * share / 100
        out[f"DEMOGRAFIA__Pct_{g}"] = part["Mujeres"] + part["Hombres"]
        for sex in part: out[f"DEMOGRAFIA__Pct_{sex}_{g}"] = part[sex]
    return pd.DataFrame(out)


if __name__ == "__main__":
    import importlib
    a = argparse.ArgumentParser(); a.add_argument("--base", required=True); a.add_argument("--sidamun", required=True); a.add_argument("--out", required=True)
    a = a.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    pca = importlib.import_module("02_profiles_pca")
    base = pd.read_csv(a.base, dtype={"Mun_Code": str}, encoding="utf-8-sig", low_memory=False)
    base = base[[c for c in base if "__" not in c]]
    d, info = read_sidamun(a.sidamun)
    info["column"] = ["__".join([r.block, *[q for q in r.group.split(" / ") if q], r.variable]) for r in info.itertuples()]
    assert info.column.is_unique and set(d.index) == set(base.Mun_Code) and d.index.is_unique
    d.columns = info.column; g = age_groups(d)
    d = pd.concat([d, g], axis=1).reindex(base.Mun_Code).reset_index(drop=True)
    extra = pd.DataFrame([dict(block="DEMOGRAFIA", group="", variable=c.split("__")[1], source="Own calculation from the INE pyramid in SIDAMUN", reference_date="2024-01-01",
                               type="number", valid=int(g[c].notna().sum()), not_available_or_censored=0, column=c) for c in g])
    info = pd.concat([info.drop(columns="pos"), extra], ignore_index=True)
    # the 44 candidate variables of the article, in the order of script 02
    sel = [line for line in SELECTED.strip().split("\n")]
    assert len(sel) == 44 and set(sel) <= set(info.column), set(sel) - set(info.column)
    info["used_in_article"] = info.column.map(dict.fromkeys(sel, "yes")).fillna("no")
    info["english_label"] = info.column.map(dict(zip(sel, pca.META.en))).fillna("")
    info[["column", "block", "group", "variable", "english_label", "used_in_article", "type", "source", "reference_date", "valid", "not_available_or_censored"]].to_csv(out / "SIDAMUN_variables.csv", index=False, encoding="utf-8-sig")
    full = pd.concat([base, d], axis=1); assert full.shape[0] == 8132 and full.columns.is_unique
    full.to_csv(out / f"{NAME}_International.csv", index=False, encoding="utf-8-sig")
    full.to_csv(out / f"{NAME}_Spanish.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")
    # input of scripts 02 and 03: rural municipalities with data in both periods, 44 variables; an empty count of schools is read as none
    keep = ["Mun_Code", "Mun_Name", "Comarca_Code", "Comarca_Name", "Prov_Code", "Prov_Name", "CCAA_Code", "CCAA_Name", "tipo_goerlich", "size_group",
            "Pop_ref", "var_acum_pct_A", "var_acum_pct_B", "behavioural_group", "lisa_I", "lisa_p_sim", "lisa_sig_quad"]
    r = full.loc[full.tipo_goerlich.str.startswith("Rural") & full.var_acum_pct_A.notna() & full.var_acum_pct_B.notna(), keep + sel].copy()
    n = [c for c in sel if "Nº centros" in c]; r[n] = r[n].fillna(0)
    r.to_csv(out / "p5a_rural_analysis_dataset.csv", sep=";", index=False, encoding="utf-8-sig")
    print(full.shape, info.shape, r.shape)
