"""¿Dónde prevenir primero? Mapa de prioridad de prevención de incendios forestales en Aragón.

Ejecutar:  .venv/Scripts/streamlit run app.py
"""
import json
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "src"))
from indice import ACCIONES, ANIOS, PESOS_DEFECTO, calcular_indice, cargar_componentes, nivel_riesgo_texto  # noqa: E402

PROC = RAIZ / "data" / "processed"
FUEGO = ["#fff5eb", "#fdd0a2", "#fd8d3c", "#e6550d", "#a63603", "#5c1a00"]
COLOR_COMP = {"hist": "#e6550d", "riesgo": "#8c2d04", "veg": "#31a354"}
NOMBRE_COMP = {k: v[0] for k, v in ACCIONES.items()}

st.set_page_config(page_title="¿Dónde prevenir primero? · Incendios Aragón", page_icon="🔥", layout="wide")


@st.cache_data
def datos():
    comp = cargar_componentes()
    hist = pd.read_csv(PROC / "historico_municipio.csv", dtype={"cod_ine": str})
    ar = pd.read_csv(PROC / "historico_aragon.csv")
    meses = pd.read_csv(PROC / "meses_provincia.csv")
    causas = pd.read_csv(PROC / "causas_aragon.csv")
    geo = json.loads((PROC / "municipios_aragon.geojson").read_text(encoding="utf-8"))
    return comp, hist, ar, meses, causas, geo


comp, hist, ar, meses, causas, geo = datos()

# ---------- Barra lateral: pesos ----------
with st.sidebar:
    st.header("⚖️ Pesos del índice")
    st.caption("Ajusta la importancia de cada factor. El mapa y el ranking se recalculan al momento.")
    w_h = st.slider("Histórico de incendios", 0.0, 1.0, PESOS_DEFECTO["hist"], 0.05)
    w_r = st.slider("Riesgo del territorio", 0.0, 1.0, PESOS_DEFECTO["riesgo"], 0.05)
    w_v = st.slider("Vegetación (combustible)", 0.0, 1.0, PESOS_DEFECTO["veg"], 0.05)
    total = w_h + w_r + w_v or 1
    st.markdown(f"**Pesos efectivos:** {w_h/total:.0%} · {w_r/total:.0%} · {w_v/total:.0%}")
    st.divider()
    fondo = st.toggle("Mapa base (necesita internet)", value=False)
    st.caption("Datos: IAEST e IDEAragon (Gobierno de Aragón), CC BY 4.0")

res = calcular_indice(comp, {"hist": w_h, "riesgo": w_r, "veg": w_v})

# ---------- Cabecera ----------
st.title("🔥 ¿Dónde prevenir primero?")
st.markdown("Prioridad de **prevención de incendios forestales** en los **731 municipios de Aragón**, "
            "combinando el histórico de incendios, el riesgo oficial del territorio y la vegetación.")
cerrados = ar[~ar["provisional"]]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Siniestros 1995–2023", f"{cerrados['siniestros'].sum():,.0f}".replace(",", "."))
c2.metric("Hectáreas afectadas 1995–2023", f"{cerrados['ha_total'].sum():,.0f}".replace(",", "."))
c3.metric("Municipios con prioridad alta o muy alta", int(res["nivel"].isin(["Alta", "Muy alta"]).sum()))
c4.metric("Municipios analizados", len(res))

tab_mapa, tab_hist, tab_rank, tab_metodo = st.tabs(["🗺️ Mapa de prioridad", "📈 Histórico", "🏆 Ranking", "ℹ️ Metodología"])

# ---------- Mapa + panel ----------
with tab_mapa:
    opciones = res["cod_ine"].tolist()
    etiquetas = {r.cod_ine: f"#{r.ranking} · {r.municipio} ({r.comarca})" for r in res.itertuples()}
    if "muni" not in st.session_state:
        st.session_state.muni = opciones[0]

    col_mapa, col_panel = st.columns([3, 2], gap="large")
    with col_mapa:
        fig = px.choropleth_map(
            res, geojson=geo, locations="cod_ine", color="indice",
            color_continuous_scale=FUEGO, range_color=(0, res["indice"].max()),
            hover_name="municipio",
            hover_data={"cod_ine": False, "ranking": True, "comarca": True, "indice": ":.2f"},
            map_style="carto-positron" if fondo else "white-bg",
            center={"lat": 41.5, "lon": -0.75}, zoom=6.1, opacity=0.9, height=640,
            labels={"indice": "Índice", "ranking": "Ranking", "comarca": "Comarca"},
        )
        fig.data[0].update(marker_line_width=0.2, marker_line_color="#999")
        sel = res[res["cod_ine"] == st.session_state.muni]
        fig.add_trace(go.Choroplethmap(
            geojson=geo, locations=sel["cod_ine"], z=[1], showscale=False, hoverinfo="skip",
            colorscale=[[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0)"]],
            marker_line_width=3, marker_line_color="#0066ff"))
        fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), coloraxis_colorbar=dict(title="Prioridad"),
                          clickmode="event+select")
        evento = st.plotly_chart(fig, use_container_width=True, on_select="rerun", selection_mode="points",
                                 key="mapa")
        try:
            puntos = evento.selection.points if evento else []
            if puntos and puntos[0].get("location") and puntos[0]["location"] != st.session_state.muni:
                st.session_state.muni = puntos[0]["location"]
                st.rerun()
        except Exception:
            pass
        st.caption("Haz clic en un municipio o búscalo en el desplegable →")

    with col_panel:
        cod = st.selectbox("Buscar municipio", opciones, key="muni", format_func=lambda c: etiquetas[c])
        m = res.set_index("cod_ine").loc[cod]
        st.subheader(f"{m['municipio']}")
        st.caption(f"{m['comarca']} · provincia de {m['provincia']}")
        a, b, c = st.columns(3)
        a.metric("Ranking", f"{m['ranking']} / {len(res)}")
        b.metric("Índice", f"{m['indice']:.2f}")
        c.metric("Prioridad", str(m["nivel"]))

        aportes = pd.DataFrame({
            "factor": [NOMBRE_COMP[k] for k in ("hist", "riesgo", "veg")],
            "aporte": [m["aporte_hist"], m["aporte_riesgo"], m["aporte_veg"]],
            "clave": ["hist", "riesgo", "veg"],
        })
        fb = px.bar(aportes, x="aporte", y="factor", orientation="h", color="clave",
                    color_discrete_map=COLOR_COMP, height=170, text_auto=".2f")
        fb.update_layout(showlegend=False, margin=dict(l=0, r=0, t=10, b=0), xaxis_title="Aporte al índice",
                         yaxis_title=None)
        st.plotly_chart(fb, use_container_width=True)

        st.markdown(
            f"- **Incendios {ANIOS[0]}–{ANIOS[1]}:** {m['siniestros_10a']:.0f} siniestros · {m['ha_10a']:,.1f} ha\n"
            f"- **Riesgo oficial:** {nivel_riesgo_texto(m['pct_riesgo_alto'])}\n"
            f"- **Superficie forestal:** {m['pct_forestal']:.0f} % del término "
            f"(bosque {m['pct_bosque']:.0f} %, matorral/pastizal {m['pct_matorral']:.0f} %)")
        st.success(f"**Acción recomendada ({NOMBRE_COMP[m['dominante']].lower()}):** {m['accion']}")

        hm = hist[hist["cod_ine"] == cod].sort_values("anio")
        fh = go.Figure()
        fh.add_bar(x=hm["anio"], y=hm["siniestros"], name="Siniestros", marker_color="#e6550d")
        fh.add_scatter(x=hm["anio"], y=hm["ha_total"], name="Hectáreas", yaxis="y2",
                       mode="lines+markers", line_color="#5c1a00")
        fh.update_layout(height=230, margin=dict(l=0, r=0, t=30, b=0), title="Histórico 1995–2025",
                         yaxis=dict(title="Siniestros"), yaxis2=dict(title="ha", overlaying="y", side="right"),
                         legend=dict(orientation="h", y=-0.25))
        st.plotly_chart(fh, use_container_width=True)

# ---------- Histórico Aragón ----------
with tab_hist:
    g1, g2 = st.columns(2)
    with g1:
        f = go.Figure()
        f.add_bar(x=ar["anio"], y=ar["siniestros"], name="Siniestros",
                  marker_color=["#fdae6b" if p else "#e6550d" for p in ar["provisional"]])
        f.add_scatter(x=ar["anio"], y=ar["ha_total"], name="Hectáreas", yaxis="y2", line_color="#5c1a00")
        f.update_layout(title="Siniestros y superficie afectada en Aragón (2024–25 provisionales)",
                        yaxis=dict(title="Siniestros"), yaxis2=dict(title="ha", overlaying="y", side="right"),
                        legend=dict(orientation="h", y=-0.2), height=420)
        st.plotly_chart(f, use_container_width=True)
    with g2:
        mm = meses[(meses["territorio"] == "Aragón") & (meses["indicador"].str.strip() == "Número de siniestros")]
        mm = mm.groupby(["n_mes", "mes"], as_index=False)["valor"].sum().sort_values("n_mes")
        mm["pct"] = mm["valor"] / mm["valor"].sum()
        f = px.bar(mm, x="mes", y="valor", text=mm["pct"].map("{:.0%}".format),
                   title=f"Siniestros por mes ({meses['anio'].min()}–{meses['anio'].max()})",
                   color="valor", color_continuous_scale=FUEGO[1:])
        f.update_layout(coloraxis_showscale=False, xaxis_title=None, yaxis_title="Siniestros", height=420)
        st.plotly_chart(f, use_container_width=True)
    g3, g4 = st.columns(2)
    ca = causas[causas["territorio"] == "Aragón"]
    with g3:
        cg = ca.groupby("grupo", as_index=False)["siniestros"].sum().sort_values("siniestros")
        cg["pct"] = cg["siniestros"] / cg["siniestros"].sum()
        f = px.bar(cg, x="siniestros", y="grupo", orientation="h", text=cg["pct"].map("{:.0%}".format),
                   title=f"Causas de los siniestros ({ca['anio'].min()}–{ca['anio'].max()})",
                   color_discrete_sequence=["#e6550d"])
        f.update_layout(yaxis_title=None, height=380)
        st.plotly_chart(f, use_container_width=True)
    with g4:
        cs = (ca[ca["grupo"] == "Negligencias y accidentes"].groupby("subgrupo", as_index=False)["siniestros"]
              .sum().sort_values("siniestros"))
        f = px.bar(cs, x="siniestros", y="subgrupo", orientation="h", title="Detalle de negligencias y accidentes",
                   color_discrete_sequence=["#a63603"])
        f.update_layout(yaxis_title=None, height=380)
        st.plotly_chart(f, use_container_width=True)

# ---------- Ranking ----------
with tab_rank:
    vista = st.radio("Nivel", ["Municipio", "Comarca"], horizontal=True)
    if vista == "Municipio":
        tabla = res[["ranking", "municipio", "comarca", "indice", "nivel", "siniestros_10a", "ha_10a",
                     "pct_riesgo_alto", "pct_forestal", "dominante"]].copy()
        tabla["dominante"] = tabla["dominante"].map(NOMBRE_COMP)
    else:
        tabla = (res.groupby("comarca")
                 .agg(indice=("indice", "mean"), municipios=("cod_ine", "count"),
                      prioridad_alta=("nivel", lambda s: int(s.isin(["Alta", "Muy alta"]).sum())),
                      siniestros_10a=("siniestros_10a", "sum"), ha_10a=("ha_10a", "sum"))
                 .sort_values("indice", ascending=False).reset_index())
        tabla.insert(0, "ranking", range(1, len(tabla) + 1))
    st.dataframe(tabla, hide_index=True, use_container_width=True, height=560,
                 column_config={"indice": st.column_config.ProgressColumn("Índice", min_value=0, max_value=1, format="%.2f"),
                                "siniestros_10a": st.column_config.NumberColumn(f"Siniestros {ANIOS[0]}–{ANIOS[1]}"),
                                "ha_10a": st.column_config.NumberColumn("ha 10 años", format="%.0f"),
                                "pct_riesgo_alto": st.column_config.NumberColumn("% riesgo alto", format="%.0f"),
                                "pct_forestal": st.column_config.NumberColumn("% forestal", format="%.0f")})
    st.download_button("⬇️ Descargar ranking (CSV)", tabla.to_csv(index=False).encode("utf-8"),
                       f"ranking_prioridad_{vista.lower()}.csv", "text/csv")

# ---------- Metodología ----------
with tab_metodo:
    st.markdown(f"""
### Índice de prioridad
**Índice = w<sub>h</sub>·Histórico + w<sub>r</sub>·Riesgo + w<sub>v</sub>·Vegetación** (pesos normalizados; por defecto 0,4 · 0,4 · 0,2). Cada factor está normalizado entre 0 y 1 (min–max) sobre los 731 municipios.

| Factor | Cálculo | Fuente |
|---|---|---|
| **Histórico** | 50 % nº de siniestros + 50 % hectáreas afectadas, {ANIOS[0]}–{ANIOS[1]} (últimos 10 años cerrados), en escala logarítmica para que unos pocos grandes incendios no aplasten al resto | IAEST, tabla 141201A03 |
| **Riesgo** | Media en la superficie del municipio de la *Clasificación del Riesgo de Incendio Forestal* (tipo 1 = máximo, tipo 7 = mínimo) | IDEAragon, `VISOR2D:zar_incendio` |
| **Vegetación** | % del término municipal cubierto por bosque (CLC 31x) o matorral y pastizal (CLC 32x) | IDEAragon, CORINE Land Cover 2018 |

El riesgo y la vegetación se agregan por municipio rasterizando las capas WMS del GeoServer de IDEAragon a 150 m/píxel.
**Validación:** la suma de los siniestros municipales coincide con el total de Aragón en todos los años, y la suma de las causas coincide con el total anual.

**Limitaciones:** 2024–2025 son datos provisionales, la acción recomendada es orientativa (depende del factor que más pesa) y el índice prioriza, no predice.

**Datos:** Aragón Open Data (IAEST e IDEAragon, Gobierno de Aragón), licencia CC BY 4.0.
""", unsafe_allow_html=True)
