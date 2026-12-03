"""Índice de prioridad de prevención por municipio (lo usan la app y el notebook).

indice = (w_h·hist_n + w_r·riesgo_n + w_v·veg_n) / (w_h + w_r + w_v), en [0, 1]

- hist_n:   histórico 2014-2023 (10 últimos años cerrados; 2024-25 son provisionales).
            0.5·minmax(log1p(siniestros)) + 0.5·minmax(log1p(ha afectadas)).
            Log porque unos pocos grandes incendios aplastarían al resto.
- riesgo_n: minmax(riesgo_medio), donde riesgo_medio es la media en la superficie del municipio
            de (7 - tipo)/6 según la Clasificación del Riesgo de Incendio Forestal (tipo 1 = máximo).
- veg_n:    minmax(% de superficie forestal: bosque + matorral/pastizal, CORINE 2018).
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
PROC = RAIZ / "data" / "processed"

ANIOS = (2014, 2023)
PESOS_DEFECTO = {"hist": 0.4, "riesgo": 0.4, "veg": 0.2}

ACCIONES = {
    "hist": ("Histórico de incendios",
             "Reforzar la vigilancia en la época de peligro, controlar las quemas agrícolas "
             "y hacer campañas de concienciación locales."),
    "riesgo": ("Riesgo del territorio",
               "Priorizar las franjas perimetrales de protección alrededor de los núcleos "
               "y un plan local de autoprotección."),
    "veg": ("Vegetación (combustible)",
            "Gestionar el combustible: desbroces, pastoreo controlado y clareos en las masas continuas."),
}


def minmax(s):
    s = s.astype(float)
    rango = s.max() - s.min()
    return (s - s.min()) / rango if rango else s * 0


def cargar_componentes():
    """Una fila por municipio con las variables brutas y normalizadas."""
    h = pd.read_csv(PROC / "historico_municipio.csv", dtype={"cod_ine": str})
    info = h[["cod_ine", "municipio", "comarca", "provincia", "sup_km2"]].drop_duplicates("cod_ine")
    ventana = h[h["anio"].between(*ANIOS)]
    hist = ventana.groupby("cod_ine")[["siniestros", "ha_total"]].sum(min_count=1).fillna(0)
    hist.columns = ["siniestros_10a", "ha_10a"]

    r = pd.read_csv(PROC / "riesgo_municipio.csv", dtype={"cod_ine": str})
    v = pd.read_csv(PROC / "vegetacion_municipio.csv", dtype={"cod_ine": str})
    df = (info.merge(hist, on="cod_ine", how="left")
              .merge(r[["cod_ine", "pct_riesgo_alto", "pct_riesgo_medio", "riesgo_medio"]], on="cod_ine", how="left")
              .merge(v[["cod_ine", "pct_bosque", "pct_matorral", "pct_forestal"]], on="cod_ine", how="left"))
    df[["siniestros_10a", "ha_10a"]] = df[["siniestros_10a", "ha_10a"]].fillna(0)

    df["hist_n"] = 0.5 * minmax(np.log1p(df["siniestros_10a"])) + 0.5 * minmax(np.log1p(df["ha_10a"]))
    df["riesgo_n"] = minmax(df["riesgo_medio"].fillna(df["riesgo_medio"].median()))
    df["veg_n"] = minmax(df["pct_forestal"].fillna(df["pct_forestal"].median()))
    return df


def calcular_indice(df, pesos=None):
    pesos = pesos or PESOS_DEFECTO
    w = np.array([pesos["hist"], pesos["riesgo"], pesos["veg"]], dtype=float)
    if w.sum() == 0:
        w = np.ones(3)
    comp = df[["hist_n", "riesgo_n", "veg_n"]].to_numpy() * w / w.sum()
    out = df.copy()
    out["aporte_hist"], out["aporte_riesgo"], out["aporte_veg"] = comp.T
    out["indice"] = comp.sum(axis=1)
    out["ranking"] = out["indice"].rank(ascending=False, method="min").astype(int)
    out["dominante"] = np.array(["hist", "riesgo", "veg"])[comp.argmax(axis=1)]
    out["accion"] = out["dominante"].map(lambda k: ACCIONES[k][1])
    out["nivel"] = pd.cut(out["indice"], [-0.01, 0.25, 0.45, 0.6, 1.01],
                          labels=["Baja", "Media", "Alta", "Muy alta"])
    return out.sort_values("ranking")


def validacion_temporal(df_comp, pesos, anios_futuros=(2024, 2025), fraccion=0.2):
    """¿Concentran los municipios más prioritarios los incendios de años que el índice NO ha visto?

    El índice solo usa el histórico 2014-2023. Se mide qué % de los siniestros y de las hectáreas
    de 2024-2025 cayó en el top `fraccion` de municipios. Al azar se esperaría `fraccion`.
    """
    h = pd.read_csv(PROC / "historico_municipio.csv", dtype={"cod_ine": str})
    fut = h[h["anio"].isin(anios_futuros)].groupby("cod_ine")[["siniestros", "ha_total"]].sum().fillna(0)
    r = calcular_indice(df_comp, pesos).set_index("cod_ine").join(fut).fillna({"siniestros": 0, "ha_total": 0})
    top = r.sort_values("indice", ascending=False).head(int(len(r) * fraccion))
    return {"pct_siniestros": 100 * top["siniestros"].sum() / r["siniestros"].sum(),
            "pct_ha": 100 * top["ha_total"].sum() / r["ha_total"].sum(),
            "n_top": len(top), "siniestros_total": r["siniestros"].sum(), "ha_total": r["ha_total"].sum()}


def nivel_riesgo_texto(pct_alto):
    if pd.isna(pct_alto):
        return "sin dato"
    if pct_alto >= 50:
        return f"Alto ({pct_alto:.0f} % del término en riesgo alto)"
    if pct_alto >= 15:
        return f"Medio ({pct_alto:.0f} % en riesgo alto)"
    return f"Bajo ({pct_alto:.0f} % en riesgo alto)"


if __name__ == "__main__":
    res = calcular_indice(cargar_componentes())
    cols = ["cod_ine", "municipio", "comarca", "provincia", "siniestros_10a", "ha_10a",
            "pct_riesgo_alto", "pct_forestal", "hist_n", "riesgo_n", "veg_n", "indice",
            "ranking", "nivel", "dominante", "accion"]
    res[cols].to_csv(PROC / "indice_prioridad.csv", index=False)
    print(res[["ranking", "municipio", "comarca", "indice", "hist_n", "riesgo_n", "veg_n", "dominante"]]
          .head(15).round(3).to_string(index=False))
    print(res["nivel"].value_counts().to_string())
