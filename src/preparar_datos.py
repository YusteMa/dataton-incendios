"""Convierte los .px del IAEST en CSV ordenados (formato largo) en data/processed/.

Salidas:
  historico_municipio.csv  cod_ine, municipio, comarca, provincia, anio, provisional,
                           siniestros, ha_total, ha_arbolada, ha_no_arbolada
  historico_aragon.csv     lo mismo para Aragón total (comprobación)
  meses_provincia.csv      anio, mes, n_mes, territorio, indicador, valor
  causas_aragon.csv        anio, territorio, causa_original, grupo, subgrupo, siniestros

Uso:  .venv/Scripts/python src/preparar_datos.py
"""
import json
import re
from pathlib import Path

import pandas as pd

from px import leer_px

RAIZ = Path(__file__).resolve().parents[1]
RAW, OUT = RAIZ / "data" / "raw", RAIZ / "data" / "processed"

INDICADORES = {
    "Número de siniestros": "siniestros",
    "Superficie forestal afectada total (Has)": "ha_total",
    "Superficie arbolada (Has)": "ha_arbolada",
    "Superficie no arbolada (Has)": "ha_no_arbolada",
}
MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto",
         "Septiembre", "Octubre", "Noviembre", "Diciembre"]


def anio(txt):
    return int(re.match(r"\s*(\d{4})", txt).group(1))


def historico():
    filas, _ = leer_px(RAW / "141201A03.px")
    df = pd.DataFrame(filas)
    df.columns = ["anio_txt", "territorio", "indicador", "valor"]
    df["indicador"] = df["indicador"].map(INDICADORES)
    ancho = df.pivot(index=["territorio", "anio_txt"], columns="indicador", values="valor").reset_index()
    ancho.columns.name = None
    ancho["anio"] = ancho["anio_txt"].map(anio)
    ancho["provisional"] = ancho["anio_txt"].str.contains("P")
    ancho = ancho.drop(columns="anio_txt")

    muni = ancho[ancho["territorio"].str.match(r"^\d{5} ")].copy()
    muni["cod_ine"] = muni["territorio"].str[:5]

    gj = json.loads((RAW / "municipios_4326.geojson").read_text(encoding="utf-8"))
    nombres = pd.DataFrame([{
        "cod_ine": str(f["properties"]["c_muni_ine"]).zfill(5),
        "municipio": f["properties"]["d_muni_ine"],
        "comarca": f["properties"]["d_comarca"],
        "provincia": f["properties"]["provincia"],
        "sup_km2": float(f["properties"]["sup_of_km2"] or 0),
    } for f in gj["features"]])
    muni = muni.merge(nombres, on="cod_ine", how="left", validate="many_to_one")
    sin_geo = muni.loc[muni["municipio"].isna(), "territorio"].unique()
    print(f"Municipios IAEST: {muni['cod_ine'].nunique()} | sin geometría: {len(sin_geo)} {list(sin_geo)[:5]}")

    cols = ["cod_ine", "municipio", "comarca", "provincia", "sup_km2", "anio", "provisional",
            "siniestros", "ha_total", "ha_arbolada", "ha_no_arbolada"]
    muni = muni[cols].sort_values(["cod_ine", "anio"])
    muni.to_csv(OUT / "historico_municipio.csv", index=False)

    ar = ancho[ancho["territorio"] == "Aragón"].drop(columns="territorio").sort_values("anio")
    ar.to_csv(OUT / "historico_aragon.csv", index=False)

    # Comprobación: suma de municipios vs total Aragón
    suma = muni.groupby("anio")["siniestros"].sum()
    comp = ar.set_index("anio")["siniestros"].to_frame("aragon").assign(suma_municipios=suma)
    print("Comprobación siniestros (Aragón vs suma municipios), últimos años:")
    print(comp.tail(6).to_string())
    return muni


def meses():
    df = pd.DataFrame(leer_px(RAW / "141201A01.px")[0])
    df.columns = ["anio_txt", "indicador", "mes", "territorio", "valor"]
    df["indicador"] = df["indicador"].str.strip()
    df["anio"] = df["anio_txt"].map(anio)
    df["provisional"] = df["anio_txt"].str.contains("P")
    df["n_mes"] = df["mes"].map({m: i + 1 for i, m in enumerate(MESES)})
    df = df.dropna(subset=["n_mes"])
    df[["anio", "provisional", "mes", "n_mes", "territorio", "indicador", "valor"]].to_csv(
        OUT / "meses_provincia.csv", index=False)
    print("Meses: indicadores", sorted(df["indicador"].unique()))


def grupo_causa(c):
    """Agrupa las causas (dos codificaciones: hasta 2020 y desde 2021) en familias comunes."""
    c0 = re.sub(r"^\[\d+\]\s*", "", c).strip()
    cod = re.match(r"\[(\d+)\]", c)
    cod = int(cod.group(1)) if cod else None
    t = c0.lower()
    if cod == 100 or t == "rayo":
        return "Rayo", "Rayo"
    if cod == 400 or t == "intencionado":
        return "Intencionado", "Intencionado"
    if cod == 500 or "desconocida" in t:
        return "Desconocida", "Desconocida"
    if cod == 600 or "reproducido" in t:
        return "Reproducido", "Reproducido"
    # Negligencias y accidentes: subgrupos
    if (cod and 210 <= cod <= 231) or t in ("quema agrícola", "quema de pastos", "quema de matorral"):
        sub = "Quemas agrícolas y ganaderas"
    elif (cod and 240 <= cod <= 250) or t in ("fumadores", "hogueras"):
        sub = "Hogueras, barbacoas y fumadores"
    elif (cod and 260 <= cod <= 270) or t in ("quema de basuras", "escape vertedero"):
        sub = "Basuras y vertederos"
    elif (cod and 310 <= cod <= 329) or t in ("líneas eléctricas", "ferrocarril"):
        sub = "Líneas eléctricas y ferrocarril"
    elif (cod and 330 <= cod <= 369 and cod != 341) or t in ("motores y máquinas", "trabajos forestales"):
        sub = "Maquinaria y herramientas"
    else:
        sub = "Otras negligencias"
    return "Negligencias y accidentes", sub


def causas():
    partes = []
    for f in ("141201B01", "141201B02"):
        df = pd.DataFrame(leer_px(RAW / f"{f}.px")[0])
        df.columns = ["anio_txt", "causa_original", "territorio", "siniestros"]
        partes.append(df)
    df = pd.concat(partes)
    df["causa_original"] = df["causa_original"].str.strip()
    # Fuera totales y el agregado "Negligencia y causas accidentales" (ya desglosado)
    df = df[~df["causa_original"].isin(["TOTAL SINIESTROS", "Negligencia y causas accidentales"])]
    df["anio"] = df["anio_txt"].map(anio)
    df["provisional"] = df["anio_txt"].str.contains("P")
    df[["grupo", "subgrupo"]] = df["causa_original"].apply(lambda c: pd.Series(grupo_causa(c)))
    df = df[df["territorio"] != "España"]
    df[["anio", "provisional", "territorio", "causa_original", "grupo", "subgrupo", "siniestros"]].to_csv(
        OUT / "causas_aragon.csv", index=False)
    ar = df[df["territorio"] == "Aragón"]
    print("Causas Aragón (todos los años):")
    print(ar.groupby("grupo")["siniestros"].sum().sort_values(ascending=False).to_string())


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    historico()
    meses()
    causas()
