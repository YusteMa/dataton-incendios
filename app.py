"""¿Dónde prevenir primero? Planificación de la prevención de incendios forestales en Aragón.

Ejecutar:  .venv/Scripts/streamlit run app.py
"""
import json
import math
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import pydeck as pdk
import streamlit as st

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "src"))
import estilo  # noqa: E402  (registra la plantilla de gráficas)
from indice import ANIOS, PESOS_DEFECTO, calcular_indice, cargar_componentes, validacion_temporal  # noqa: E402

PROC = RAIZ / "data" / "processed"
RAMPA = [(255, 244, 214), (255, 224, 102), (252, 196, 25), (247, 103, 7), (201, 42, 42), (95, 15, 15)]
COLOR_NIVEL = {"Baja": "#fcc419", "Media": "#f76707", "Alta": "#c92a2a", "Muy alta": "#5f0f0f"}
COLOR_FACTOR = {"hist": "#f76707", "riesgo": "#c92a2a", "veg": "#2b5d3f"}
NOMBRE_FACTOR = {"hist": "Histórico de incendios", "riesgo": "Riesgo oficial", "veg": "Vegetación combustible"}
ESCENARIOS = {"Equilibrado": (PESOS_DEFECTO["hist"], PESOS_DEFECTO["riesgo"], PESOS_DEFECTO["veg"]), "Donde más ha ardido": (1.0, 0.0, 0.0),
              "Riesgo oficial": (0.0, 1.0, 0.0), "Combustible forestal": (0.2, 0.3, 0.5)}
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
         "octubre", "noviembre", "diciembre"]

st.set_page_config(page_title="¿Dónde prevenir primero? Incendios forestales en Aragón", layout="wide",
                   initial_sidebar_state="collapsed")

st.markdown("""
<style>
:root { --tinta:#18231d; --tinta2:#5b665f; --linea:#dfe3df; --fondo:#f6f7f5; --verde:#2b5d3f; }
html, body, [class*="css"], .stApp { font-family:"Segoe UI Variable Text","Segoe UI",system-ui,sans-serif; color:var(--tinta); }
.stApp { background:var(--fondo); }
header[data-testid="stHeader"], #MainMenu, footer, [data-testid="stToolbar"], [data-testid="stSidebarCollapsedControl"] { display:none !important; }
.block-container { padding:1.1rem 2rem 2rem 2rem !important; max-width:1500px; }
h1,h2,h3,.din { font-family:Bahnschrift,"DIN Alternate","Arial Narrow",sans-serif; color:var(--tinta); }
.cab h1 { font-size:2.2rem; font-weight:600; margin:0; padding:0; line-height:1.05; }
.cab p { margin:.25rem 0 0 0; color:var(--tinta2); font-size:.97rem; }
.cifras { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:1.6rem; margin:.4rem 0 1rem 0; }
.cifra { border-top:3px solid var(--tinta); padding-top:.45rem; }
.cifra b { display:block; font-family:Bahnschrift,sans-serif; font-weight:600; font-size:1.9rem; line-height:1.05; }
.cifra span { color:var(--tinta2); font-size:.86rem; line-height:1.3; display:block; margin-top:.15rem; }
.cifra.calor { border-top-color:#c92a2a; }
.tit { font-family:Bahnschrift,sans-serif; font-size:1.15rem; font-weight:600; margin:.2rem 0 .35rem 0; }
.nota { color:var(--tinta2); font-size:.86rem; }
.ficha { background:#fff; border:1px solid var(--linea); border-radius:6px; padding:1rem 1.2rem; }
.ficha h2 { font-size:1.75rem; font-weight:600; margin:0; padding:0; line-height:1.1; }
.ficha .sub { color:var(--tinta2); font-size:.88rem; margin:.15rem 0 .7rem 0; }
.nivel { color:#fff; font-family:Bahnschrift,sans-serif; font-weight:600; font-size:.98rem; padding:.2rem .6rem; border-radius:4px; display:inline-block; }
.factor { margin:.4rem 0; }
.factor .et { display:flex; justify-content:space-between; font-size:.84rem; }
.factor .et em { font-style:normal; color:var(--tinta2); }
.barra { height:8px; background:#eef0ee; border-radius:4px; margin-top:3px; }
.barra div { height:8px; border-radius:4px; }
.porque { font-size:.95rem; line-height:1.5; }
.accion { border-left:4px solid var(--verde); background:#eef4f0; padding:.7rem .9rem; font-size:.93rem; }
.accion b { display:block; margin-bottom:.2rem; color:var(--verde); }
.leyenda { display:flex; align-items:center; gap:.6rem; font-size:.8rem; color:var(--tinta2); margin-top:.3rem; }
.leyenda .rampa { width:160px; height:10px; border-radius:2px; background:linear-gradient(90deg,#fff4d6,#ffe066,#fcc419,#f76707,#c92a2a,#5f0f0f); }
[data-testid="stTabs"] > div > div > div > button p { font-family:Bahnschrift,sans-serif; font-size:1.08rem; }
[data-testid="stTabs"] [aria-selected="true"] p { color:var(--tinta); font-weight:600; }
</style>
""", unsafe_allow_html=True)


def es(n, dec=0):
    return f"{n:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def color_rampa(v):
    v = min(max(v, 0), 1) * (len(RAMPA) - 1)
    i = min(int(v), len(RAMPA) - 2)
    t = v - i
    a, b = RAMPA[i], RAMPA[i + 1]
    return [int(a[k] + (b[k] - a[k]) * t) for k in range(3)] + [235]


def bbox(geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    xs = [p[0] for poly in polys for p in poly[0]]
    ys = [p[1] for poly in polys for p in poly[0]]
    return min(xs), min(ys), max(xs), max(ys)


@st.cache_data
def datos():
    comp = cargar_componentes()
    hist = pd.read_csv(PROC / "historico_municipio.csv", dtype={"cod_ine": str})
    meses = pd.read_csv(PROC / "meses_provincia.csv")
    causas = pd.read_csv(PROC / "causas_aragon.csv")
    geo = json.loads((PROC / "municipios_aragon.geojson").read_text(encoding="utf-8"))
    cajas = {f["id"]: bbox(f["geometry"]) for f in geo["features"]}
    return comp, hist, meses, causas, geo, cajas


comp, hist, meses, causas, geo, cajas = datos()


@st.cache_data
def validar(w_h, w_r, w_v):
    return validacion_temporal(comp, {"hist": w_h, "riesgo": w_r, "veg": w_v}, h=hist)

# ---------- Estado ----------
for k, v in zip(("w_h", "w_r", "w_v"), ESCENARIOS["Equilibrado"]):
    st.session_state.setdefault(k, v)
st.session_state.setdefault("escenario", "Equilibrado")


def marcar_personalizado():
    st.session_state.escenario = None


def aplicar_escenario():
    if st.session_state.escenario in ESCENARIOS:
        st.session_state.w_h, st.session_state.w_r, st.session_state.w_v = ESCENARIOS[st.session_state.escenario]


pesos = {"hist": st.session_state.w_h, "riesgo": st.session_state.w_r, "veg": st.session_state.w_v}
res_total = calcular_indice(comp, pesos)

# ---------- Cabecera y filtros ----------
zonas = (["Todo Aragón"] + [f"Provincia de {p}" for p in ("Huesca", "Teruel", "Zaragoza")]
         + [f"Comarca: {c}" for c in sorted(res_total["comarca"].unique())])
st.markdown("<div class='cab'><h1>¿Dónde prevenir primero?</h1>"
            "<p>Planifica la campaña de prevención de incendios forestales: qué municipios atender primero y por qué.</p></div>",
            unsafe_allow_html=True)
c_zona, c_esc, c_pes, _ = st.columns([1.3, 2.6, 0.6, 0.9], vertical_alignment="bottom")
with c_zona:
    zona = st.selectbox("Tu zona de trabajo", zonas, key="zona")
with c_esc:
    st.segmented_control("Criterio de prioridad", list(ESCENARIOS), key="escenario", on_change=aplicar_escenario)
with c_pes:
    with st.popover("Pesos", use_container_width=True):
        st.slider("Histórico de incendios", 0.0, 1.0, step=0.05, key="w_h", on_change=marcar_personalizado)
        st.slider("Riesgo oficial", 0.0, 1.0, step=0.05, key="w_r", on_change=marcar_personalizado)
        st.slider("Vegetación combustible", 0.0, 1.0, step=0.05, key="w_v", on_change=marcar_personalizado)
        st.caption("Si mueves los pesos a mano, el criterio pasa a ser personalizado.")
st.markdown("<div style='border-bottom:2px solid #18231d;margin:.5rem 0 .2rem 0'></div>", unsafe_allow_html=True)

if zona.startswith("Provincia de "):
    prov = zona.removeprefix("Provincia de ")
    res = res_total[res_total["provincia"] == prov].copy()
elif zona.startswith("Comarca: "):
    res = res_total[res_total["comarca"] == zona.removeprefix("Comarca: ")].copy()
    prov = res["provincia"].mode()[0]
else:
    res, prov = res_total.copy(), None
res["puesto"] = res["indice"].rank(ascending=False, method="min").astype(int)
res = res.sort_values("puesto")
por_cod = res.set_index("cod_ine")
if st.session_state.get("muni") not in por_cod.index:
    st.session_state.muni = res.iloc[0]["cod_ine"]
nombre_zona = "Aragón" if prov is None and zona == "Todo Aragón" else zona.replace("Comarca: ", "la comarca ").replace("Provincia de ", "la provincia de ")

tab_plan, tab_est, tab_fia = st.tabs(["Planificar", "Estadísticas de la zona", "Método y fiabilidad"])

# =====================================================================
with tab_plan:
    # --- Cifras de la zona ---
    prio = res[res["nivel"].isin(["Alta", "Muy alta"])]
    ha_tot = res["ha_10a"].sum()
    pct_ha = 100 * prio["ha_10a"].sum() / ha_tot if ha_tot else 0
    dom = prio["dominante"].value_counts()
    mm = meses[(meses["indicador"].str.strip() == "Número de siniestros")
               & (meses["territorio"] == (prov or "Aragón"))].groupby("n_mes")["valor"].sum()
    mes_top = int(mm.idxmax())
    pct_mes = 100 * mm.max() / mm.sum()
    st.markdown(f"""
<div class="cifras">
  <div class="cifra calor"><b>{len(prio)} de {len(res)}</b><span>municipios en prioridad alta o muy alta en {nombre_zona}</span></div>
  <div class="cifra"><b>{es(pct_ha)} %</b><span>de las hectáreas quemadas en {ANIOS[0]}–{ANIOS[1]} fueron en esos municipios</span></div>
  <div class="cifra"><b>{NOMBRE_FACTOR[dom.index[0]] if len(dom) else '—'}</b><span>es lo que más pesa en ellos ({dom.iloc[0] if len(dom) else 0} de {len(prio)})</span></div>
  <div class="cifra"><b>{MESES[mes_top - 1].capitalize()}</b><span>es el mes con más incendios en {('la provincia de ' + prov) if prov else 'Aragón'} ({es(pct_mes)} % del año)</span></div>
</div>""", unsafe_allow_html=True)

    # --- Mapa + lista ---
    col_mapa, col_lista = st.columns([1.35, 1], gap="large")
    with col_mapa:
        feats = []
        for f in geo["features"]:
            if f["id"] not in por_cod.index:
                continue
            r = por_cod.loc[f["id"]]
            feats.append({"type": "Feature", "geometry": f["geometry"], "properties": {
                "cod_ine": f["id"], "municipio": r["municipio"], "comarca": r["comarca"], "puesto": int(r["puesto"]),
                "nivel": str(r["nivel"]).lower(), "relleno": color_rampa(r["indice"] / max(res_total["indice"].max(), 1e-9))}})
        bb = [cajas[c] for c in res["cod_ine"]]
        x0, y0 = min(b[0] for b in bb), min(b[1] for b in bb)
        x1, y1 = max(b[2] for b in bb), max(b[3] for b in bb)
        zoom = min(math.log2(360 * 620 / 256 / max(x1 - x0, 1e-3)), math.log2(170 * 520 / 256 / max(y1 - y0, 1e-3))) - 0.75
        capa = pdk.Layer("GeoJsonLayer", {"type": "FeatureCollection", "features": feats}, id="municipios",
                         pickable=True, stroked=True, filled=True, get_fill_color="properties.relleno",
                         get_line_color=[255, 255, 255, 170], line_width_min_pixels=0.5, auto_highlight=True,
                         highlight_color=[43, 93, 63, 170])
        capa_sel = pdk.Layer("GeoJsonLayer", {"type": "FeatureCollection",
                             "features": [f for f in geo["features"] if f["id"] == st.session_state.muni]},
                             id="seleccion", stroked=True, filled=False, get_line_color=[24, 35, 29], line_width_min_pixels=3)
        deck = pdk.Deck(layers=[capa, capa_sel], map_style=None,
                        views=[pdk.View(type="MapView", controller={"scrollZoom": False, "dragPan": True,
                                                                    "doubleClickZoom": True})],
                        initial_view_state=pdk.ViewState(latitude=(y0 + y1) / 2, longitude=(x0 + x1) / 2, zoom=min(zoom, 10)),
                        tooltip={"html": "<b>{municipio}</b><br/>{comarca}<br/>Puesto {puesto}, prioridad {nivel}",
                                 "style": {"backgroundColor": "#18231d", "color": "white", "fontSize": "13px"}})
        ev = st.pydeck_chart(deck, on_select="rerun", selection_mode="single-object",
                             key=f"mapa_{zona}_{st.session_state.muni}", height=520)
        try:
            objs = ev.selection.get("objects", {}).get("municipios", []) if ev else []
            if objs:
                cod_click = (objs[0].get("properties") or objs[0]).get("cod_ine")
                if cod_click and cod_click != st.session_state.muni:
                    st.session_state.muni = cod_click
                    st.rerun()
        except Exception:
            pass
        st.markdown("<div class='leyenda'><span>Menor prioridad</span><div class='rampa'></div><span>Mayor prioridad</span>"
                    "<span style='margin-left:auto'>Pulsa un municipio del mapa o de la lista</span></div>",
                    unsafe_allow_html=True)

    with col_lista:
        st.markdown("<div class='tit'>Lista de prioridades</div>", unsafe_allow_html=True)
        lista = res[["puesto", "municipio", "nivel", "tipo_nombre", "cod_ine"]].copy()
        lista["nivel"] = lista["nivel"].astype(str)
        sel_lista = st.dataframe(
            lista.drop(columns="cod_ine"), hide_index=True, use_container_width=True, height=440,
            on_select="rerun", selection_mode="single-row", key=f"lista_{zona}_{st.session_state.muni}_{pesos}",
            column_config={"puesto": st.column_config.NumberColumn("Puesto", width="small"),
                           "municipio": "Municipio", "nivel": "Prioridad",
                           "tipo_nombre": "Tipo"})
        filas = sel_lista.selection.rows if sel_lista else []
        if filas:
            cod_l = lista.iloc[filas[0]]["cod_ine"]
            if cod_l != st.session_state.muni:
                st.session_state.muni = cod_l
                st.rerun()
        st.download_button(f"Descargar plan de prioridades ({len(res)} municipios)",
                           res[["puesto", "municipio", "comarca", "provincia", "nivel", "indice", "tipo_nombre", "punto_ciego", "accion",
                                "siniestros_10a", "ha_10a", "pct_riesgo_alto", "pct_forestal"]]
                           .to_csv(index=False).encode("utf-8"),
                           f"plan_prioridades_{zona.replace(' ', '_').replace(':', '')}.csv", "text/csv",
                           use_container_width=True)

    # --- Ficha horizontal ---
    m = por_cod.loc[st.session_state.muni]
    aportes = {k: m[f"aporte_{k}"] for k in ("riesgo", "veg", "hist")}
    maxa = max(max(aportes.values()), 1e-9)
    barras = "".join(
        f"<div class='factor'><div class='et'><span>{NOMBRE_FACTOR[k]}</span><em>{es(v, 2)}</em></div>"
        f"<div class='barra'><div style='width:{100*v/maxa:.0f}%;background:{COLOR_FACTOR[k]}'></div></div></div>"
        for k, v in aportes.items())
    if m["siniestros_10a"] == 0:
        txt_hist = f"no ha tenido incendios en {ANIOS[0]}–{ANIOS[1]}"
    else:
        txt_hist = (f"ha tenido {es(m['siniestros_10a'])} incendios en {ANIOS[0]}–{ANIOS[1]}, "
                    f"con {es(m['ha_10a'], 1)} ha quemadas")
    porque = (f"El {es(m['pct_riesgo_alto'])} % de su término está clasificado como riesgo alto de incendio y el "
              f"{es(m['pct_forestal'])} % es monte (bosque, matorral o pasto). Además, {txt_hist}.")
    st.write("")
    f1, f2, f3 = st.columns([1.05, 1.15, 1.1], gap="large")
    with f1:
        st.markdown(f"""<div class="ficha"><h2>{m['municipio']}</h2>
<div class="sub">{m['comarca']}, provincia de {m['provincia']}</div>
<span class="nivel" style="background:{COLOR_NIVEL[str(m['nivel'])]}">Prioridad {str(m['nivel']).lower()}</span>
<span style="margin-left:.8rem;font-family:Bahnschrift;font-size:1.2rem;font-weight:600">{m['puesto']}</span>
<span class="nota"> de {len(res)} en {nombre_zona}</span>
<div style="margin-top:.55rem;font-size:.92rem"><b>{m['tipo_nombre']}</b>{"<span style='margin-left:.5rem;border:1.5px solid #18231d;border-radius:4px;padding:0 .35rem;font-size:.8rem'>Punto ciego</span>" if m['punto_ciego'] else ""}</div>
<div style="margin-top:.8rem">{barras}</div></div>""", unsafe_allow_html=True)
    with f2:
        st.markdown(f"<div class='tit'>Por qué está aquí</div><div class='porque'>{porque}</div>"
                    f"<div class='accion' style='margin-top:.8rem'><b>Qué hacer primero</b>{m['accion']}</div>",
                    unsafe_allow_html=True)
    with f3:
        hm = hist[hist["cod_ine"] == st.session_state.muni].sort_values("anio")
        fh = go.Figure(go.Bar(x=hm["anio"], y=hm["siniestros"].fillna(0), marker_color="#f76707",
                              customdata=hm["ha_total"].fillna(0),
                              hovertemplate="%{x}: %{y} incendios, %{customdata:,.1f} ha<extra></extra>"))
        if hm["ha_total"].fillna(0).max() > 0:
            peor = hm.loc[hm["ha_total"].idxmax()]
            fh.add_annotation(x=peor["anio"], y=peor["siniestros"], text=f"{es(peor['ha_total'])} ha", showarrow=False,
                              yshift=11, font=dict(size=11, color="#5f0f0f"))
        fh.update_layout(height=230, margin=dict(l=0, r=0, t=36, b=0), bargap=0.25,
                         title=dict(text="Incendios por año, 1995–2025", font=dict(size=14)),
                         yaxis=dict(title=None, rangemode="tozero"), xaxis=dict(title=None))
        st.plotly_chart(fh, use_container_width=True, config={"displayModeBar": False})

    # --- Cuatro tipos de municipio ---
    st.write("")
    ciegos = res_total[res_total["punto_ciego"]]
    h10 = hist[hist["anio"].between(*ANIOS)].groupby("cod_ine")["siniestros"].sum()
    pct_ciegos = 100 * h10[h10.index.isin(ciegos["cod_ine"])].sum() / h10.sum()
    st.markdown(f"<div class='cifras' style='grid-template-columns:auto 1fr;gap:1.2rem;margin:.6rem 0 .4rem 0'>"
                f"<div class='cifra calor'><b>{len(ciegos)} puntos ciegos</b></div>"
                f"<div class='porque' style='align-self:center'>Municipios con <b>riesgo oficial bajo</b> que, aun así, "
                f"suman el <b>{es(pct_ciegos)} % de los incendios</b> de Aragón en {ANIOS[0]}–{ANIOS[1]}: "
                f"{', '.join(ciegos.sort_values('hist_n', ascending=False)['municipio'].head(4))}… "
                f"En la gráfica, con borde negro.</div></div>", unsafe_allow_html=True)
    st.markdown("<div class='tit'>Cuatro tipos de municipio, cuatro formas de prevenir</div>"
                "<div class='nota'>Dónde ha ardido y dónde el riesgo oficial es alto casi no coinciden en Aragón. "
                "Cruzarlos dice qué tipo de prevención necesita cada municipio. Pulsa un punto para ver su ficha.</div>",
                unsafe_allow_html=True)
    corte_h, corte_r = res_total["hist_n"].median(), res_total["riesgo_n"].median()
    q = res.reset_index(drop=True)
    q["tamano"] = 6 + 14 * q["indice"] / res_total["indice"].max()
    fq = go.Figure()
    fq.add_trace(go.Scatter(
        x=q["riesgo_n"], y=q["hist_n"], mode="markers", customdata=q[["cod_ine", "municipio", "puesto"]],
        marker=dict(size=q["tamano"], color=[COLOR_NIVEL[str(n)] for n in q["nivel"]], opacity=0.8,
                    line=dict(width=[2 if c else 0.5 for c in q["punto_ciego"]],
                              color=["#18231d" if c else "white" for c in q["punto_ciego"]])),
        hovertemplate="<b>%{customdata[1]}</b><br>Puesto %{customdata[2]}<extra></extra>", name=""))
    s = q[q["cod_ine"] == st.session_state.muni]
    fq.add_trace(go.Scatter(x=s["riesgo_n"], y=s["hist_n"], mode="markers+text", text=s["municipio"],
                            textposition="top center", hoverinfo="skip", name="",
                            marker=dict(size=22, color="rgba(0,0,0,0)", line=dict(width=2.5, color="#18231d"))))
    fq.add_vline(x=corte_r, line_color="#b8bfba", line_width=1)
    fq.add_hline(y=corte_h, line_color="#b8bfba", line_width=1)
    for x, y, xa, ya, t in [(1, 1, "right", "top", "<b>Arde y es de riesgo</b><br>prioridad máxima"),
                            (0, 1, "left", "top", "<b>Arde aunque el riesgo sea bajo</b><br>causas humanas: vigilancia y concienciación"),
                            (1, 0, "right", "bottom", "<b>No arde, pero es de riesgo</b><br>prevención estructural: franjas y desbroces"),
                            (0, 0, "left", "bottom", "<b>Ni arde ni es de riesgo</b><br>no es la primera urgencia")]:
        fq.add_annotation(x=x, y=y, xref="x domain", yref="y domain", xanchor=xa, yanchor=ya, text=t, showarrow=False,
                          align="left" if xa == "left" else "right", font=dict(size=12, color="#5b665f"),
                          bgcolor="rgba(246,247,245,.85)")
    fq.update_layout(height=470, showlegend=False, margin=dict(l=10, r=10, t=10, b=40),
                     xaxis=dict(title="Riesgo oficial del territorio →", range=[-0.03, 1.03], showticklabels=False),
                     yaxis=dict(title="Histórico de incendios →", range=[-0.03, 1.03], showticklabels=False,
                                showgrid=False))
    ev_q = st.plotly_chart(fq, use_container_width=True, on_select="rerun", selection_mode="points",
                           key=f"cuad_{zona}_{st.session_state.muni}", config={"displayModeBar": False})
    try:
        pts = ev_q.selection.points if ev_q else []
        if pts and pts[0].get("curve_number", 0) == 0:
            cod_q = q.iloc[pts[0]["point_index"]]["cod_ine"]
            if cod_q != st.session_state.muni:
                st.session_state.muni = cod_q
                st.rerun()
    except Exception:
        pass

# =====================================================================
with tab_est:
    cods = set(res["cod_ine"])
    hz = hist[hist["cod_ine"].isin(cods)].groupby(["anio", "provisional"], as_index=False)[["siniestros", "ha_total"]].sum()
    terr = prov or "Aragón"
    e1, e2 = st.columns(2, gap="large")
    with e1:
        f = go.Figure()
        f.add_bar(x=hz["anio"], y=hz["siniestros"], name="Incendios",
                  marker_color=["#fcc419" if p else "#f76707" for p in hz["provisional"]])
        f.add_scatter(x=hz["anio"], y=hz["ha_total"], name="Hectáreas quemadas", yaxis="y2", mode="lines",
                      line=dict(color="#5f0f0f", width=2))
        peor = hz.loc[hz["ha_total"].idxmax()]
        f.update_layout(title=f"En {nombre_zona}, el peor año fue {int(peor['anio'])} ({es(peor['ha_total'])} ha)", height=380,
                        yaxis=dict(title="Incendios", rangemode="tozero"),
                        yaxis2=dict(title="Hectáreas", overlaying="y", side="right", rangemode="tozero", showgrid=False))
        estilo.pie_fuente(f, "2024 y 2025 (en amarillo) son provisionales. Fuente: IAEST")
        st.plotly_chart(f, use_container_width=True)
    with e2:
        conc = res.sort_values("siniestros_10a", ascending=False)
        acum = conc["siniestros_10a"].cumsum() / max(conc["siniestros_10a"].sum(), 1)
        n50 = min(int((acum < 0.5).sum()) + 1, len(res))
        f = go.Figure(go.Scatter(x=100 * (pd.Series(range(1, len(acum) + 1)) / len(acum)), y=100 * acum.values,
                                 mode="lines", line=dict(color="#c92a2a", width=3), fill="tozeroy",
                                 fillcolor="rgba(247,103,7,.12)"))
        f.add_shape(type="line", x0=0, y0=0, x1=100, y1=100, line=dict(dash="dot", color="#b8bfba"))
        tit_c = (f"El {es(100*n50/len(res))} % de los municipios suma la mitad de los incendios"
                 if conc["siniestros_10a"].sum() > 0 else "No hubo incendios en esta zona en el periodo")
        f.update_layout(title=tit_c, height=380,
                        xaxis=dict(title="% de municipios, de más a menos incendios"),
                        yaxis=dict(title="% acumulado de incendios", range=[0, 101]))
        estilo.pie_fuente(f, f"{nombre_zona.capitalize()}, {ANIOS[0]}–{ANIOS[1]}. Fuente: IAEST")
        st.plotly_chart(f, use_container_width=True)
    e3, e4 = st.columns(2, gap="large")
    with e3:
        mz = meses[(meses["territorio"] == terr) & (meses["indicador"].str.strip() == "Número de siniestros")]
        mz = mz.groupby("n_mes", as_index=False)["valor"].sum()
        mz["pct"] = 100 * mz["valor"] / mz["valor"].sum()
        top3 = set(mz.nlargest(3, "pct")["n_mes"])
        f = go.Figure(go.Bar(x=[MESES[i - 1][:3] for i in mz["n_mes"]], y=mz["pct"],
                             text=mz["pct"].round(0).astype(int).astype(str) + " %", textposition="outside",
                             marker_color=["#f76707" if n in top3 else "#d5d9d5" for n in mz["n_mes"]]))
        f.update_layout(title=f"Cuándo arde: incendios por mes en {terr}", height=360,
                        yaxis=dict(title="% de los incendios", rangemode="tozero"))
        estilo.pie_fuente(f, f"{meses['anio'].min()}–{meses['anio'].max()}. Dato provincial. Fuente: IAEST")
        st.plotly_chart(f, use_container_width=True)
    with e4:
        cz = causas[causas["territorio"] == terr]
        cg = cz.groupby("grupo", as_index=False)["siniestros"].sum().sort_values("siniestros")
        cg["pct"] = 100 * cg["siniestros"] / cg["siniestros"].sum()
        humana = cg[cg["grupo"].isin(["Negligencias y accidentes", "Intencionado"])]["pct"].sum()
        f = go.Figure(go.Bar(x=cg["pct"], y=cg["grupo"], orientation="h", text=cg["pct"].round(0).astype(int).astype(str) + " %",
                             textposition="outside",
                             marker_color=["#f76707" if g in ("Negligencias y accidentes", "Intencionado") else "#c3c9c4"
                                           for g in cg["grupo"]]))
        f.update_layout(title=f"Por qué arde: el {es(humana)} % tiene causa humana en {terr}", height=360,
                        xaxis=dict(title="% de los incendios, 2001–2025"))
        estilo.pie_fuente(f, "Dato provincial. Fuente: IAEST")
        st.plotly_chart(f, use_container_width=True)

# =====================================================================
with tab_fia:
    st.markdown("<div class='tit'>¿Señala el índice dónde se quemó después?</div>", unsafe_allow_html=True)
    st.markdown(f"El índice solo usa incendios hasta **{ANIOS[1]}**. Comprobamos qué pasó en **2024 y 2025**, años que "
                "no ha visto: ¿cuánto de lo que ardió en Aragón cayó en el **20 % de municipios** que marca como "
                "prioritarios? Al azar sería un 20 %.")
    filas_v = []
    for nombre, w in {"Criterio actual": pesos, "Solo histórico": {"hist": 1, "riesgo": 0, "veg": 0},
                      "Solo riesgo oficial": {"hist": 0, "riesgo": 1, "veg": 0}}.items():
        v = validar(w["hist"], w["riesgo"], w["veg"])
        filas_v += [{"ranking": nombre, "medida": "Incendios", "valor": v["pct_siniestros"]},
                    {"ranking": nombre, "medida": "Hectáreas quemadas", "valor": v["pct_ha"]}]
    filas_v += [{"ranking": "Al azar", "medida": m_, "valor": 20} for m_ in ("Incendios", "Hectáreas quemadas")]
    dv = pd.DataFrame(filas_v)
    va = dv[dv["ranking"] == "Criterio actual"].set_index("medida")["valor"]
    fv = px.bar(dv, x="valor", y="ranking", color="medida", barmode="group", orientation="h",
                text=dv["valor"].round(0).astype(int).astype(str) + " %", height=340,
                color_discrete_map={"Incendios": "#fcc419", "Hectáreas quemadas": "#c92a2a"},
                category_orders={"ranking": ["Criterio actual", "Solo histórico", "Solo riesgo oficial", "Al azar"]})
    fv.add_vline(x=20, line_dash="dot", line_color="#5b665f")
    fv.update_layout(title=f"El 20 % señalado concentró el {va['Hectáreas quemadas']:.0f} % de las hectáreas quemadas en 2024–2025",
                     xaxis_title="% de lo ocurrido en 2024–2025", yaxis_title=None)
    st.plotly_chart(fv, use_container_width=True)
    st.caption("Cautela: 2024 y 2025 son provisionales y fueron años con poca superficie quemada, así que pocos incendios "
               "pesan mucho. Es una primera comprobación. El índice ordena prioridades; no predice incendios.")
    st.markdown(f"""
<div class='tit' style='margin-top:1rem'>Cómo se calcula</div>

**Índice = peso del histórico × histórico + peso del riesgo × riesgo + peso de la vegetación × vegetación.** Pesos por defecto: {es(PESOS_DEFECTO['hist'], 1)}, {es(PESOS_DEFECTO['riesgo'], 1)} y {es(PESOS_DEFECTO['veg'], 1)}. Cada factor va de 0 a 1 respecto a los 731 municipios.

| Factor | Cómo se calcula | Fuente |
|---|---|---|
| Histórico | Mitad número de incendios, mitad hectáreas quemadas, {ANIOS[0]}–{ANIOS[1]}, en escala logarítmica para que un único gran incendio no lo domine todo | IAEST, tabla 141201A03 |
| Riesgo oficial | Media en el término municipal de la Clasificación del Riesgo de Incendio Forestal (tipo 1, el máximo; tipo 7, el mínimo) | IDEAragon, capa `zar_incendio` |
| Vegetación | Parte del término cubierta por bosque, matorral o pastizal | IDEAragon, CORINE Land Cover 2018 |

Riesgo y vegetación se calculan por municipio a partir de las capas WMS de IDEAragon a 150 m por píxel. Comprobado: la suma de incendios de los municipios coincide con el total de Aragón en todos los años, y la de causas con el total anual. Los cuatro tipos de municipio se separan por la mediana de Aragón en histórico y en riesgo.

Datos de Aragón Open Data (IAEST e IDEAragon, Gobierno de Aragón), licencia CC BY 4.0.
""", unsafe_allow_html=True)
