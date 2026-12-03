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
import graficas  # noqa: E402  (G1-G7, las mismas funciones que generan las PNG de las slides)
from indice import (ANIOS, PESOS_DEFECTO, TIPOS, calcular_indice, cargar_componentes,  # noqa: E402
                    validacion_temporal)

PROC = RAIZ / "data" / "processed"
RAMPA = [(255, 244, 214), (255, 224, 102), (252, 196, 25), (247, 103, 7), (201, 42, 42), (95, 15, 15)]
COLOR_NIVEL = {"Baja": "#fcc419", "Media": "#f76707", "Alta": "#c92a2a", "Muy alta": "#5f0f0f"}
COLOR_FACTOR = {"hist": "#f76707", "riesgo": "#c92a2a", "veg": "#2b5d3f"}
NOMBRE_FACTOR = {"hist": "Histórico de incendios", "riesgo": "Riesgo oficial", "veg": "Vegetación combustible"}
# Tipo de municipio: color con significado (rojo = todo a la vez, naranja = causas humanas,
# verde = prevención estructural sobre la vegetación, gris = no urgente)
COLOR_TIPO = {"arde_riesgo": "#8f1d1d", "arde_sin_riesgo": "#e8590c", "riesgo_sin_arder": "#2b5d3f", "ni_ni": "#cfd4cc"}
COLOR_CIEGO = "#e8590c"
ESCENARIOS = {"Equilibrado": (PESOS_DEFECTO["hist"], PESOS_DEFECTO["riesgo"], PESOS_DEFECTO["veg"]), "Donde más ha ardido": (1.0, 0.0, 0.0),
              "Riesgo oficial": (0.0, 1.0, 0.0), "Combustible forestal": (0.2, 0.3, 0.5)}
VISTAS = ["Mapa", "Cuatro tipos", "Ranking"]
CAPAS = ["Prioridad", "Tipo de municipio", "Puntos ciegos"]
CAPITALES = {"50297": "Zaragoza", "22125": "Huesca", "44216": "Teruel"}
ALTO_PANEL = 560
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
         "octubre", "noviembre", "diciembre"]

st.set_page_config(page_title="¿Dónde prevenir primero? Incendios forestales en Aragón", layout="wide",
                   initial_sidebar_state="collapsed")

st.markdown("""
<style>
:root { --tinta:#18231d; --tinta2:#5b665f; --linea:#dfe3df; --fondo:#f6f7f5; --verde:#2b5d3f; --fuego:#c92a2a; }
html, body, [class*="css"], .stApp { font-family:"Segoe UI Variable Text","Segoe UI",system-ui,sans-serif; color:var(--tinta); }
.stApp { background:var(--fondo); }
header[data-testid="stHeader"], #MainMenu, footer, [data-testid="stToolbar"], [data-testid="stSidebarCollapsedControl"] { display:none !important; }
.block-container { padding:1.1rem 2rem 2rem 2rem !important; max-width:1500px; }
h1,h2,h3,.din { font-family:Bahnschrift,"DIN Alternate","Arial Narrow",sans-serif; color:var(--tinta); }
.cab h1 { font-size:2.2rem; font-weight:600; margin:0; padding:0; line-height:1.05; }
.cab p { margin:.25rem 0 0 0; color:var(--tinta2); font-size:.97rem; }

/* Controles: zona, criterio y pesos juntos a la izquierda; bajan de línea si no caben */
.st-key-controles [data-testid="stHorizontalBlock"] { flex-wrap:wrap; row-gap:.5rem; justify-content:flex-start; }
.st-key-controles [data-testid="stColumn"]:nth-child(1) { flex:0 1 300px !important; min-width:min(240px,100%) !important; }
.st-key-controles [data-testid="stColumn"]:nth-child(2) { flex:0 1 auto !important; width:auto !important; min-width:0 !important; }
.st-key-controles [data-testid="stColumn"]:nth-child(3) { flex:0 0 130px !important; min-width:130px !important; }

/* Pestañas principales: que parezcan el menú de la app */
[data-testid="stTabs"] [data-baseweb="tab-list"] { gap:1.6rem; border-bottom:1px solid var(--linea); }
[data-testid="stTabs"] button[role="tab"] { padding:.55rem 0 .6rem 0; }
[data-testid="stTabs"] button[role="tab"] p { font-family:Bahnschrift,sans-serif; font-size:1.18rem; color:var(--tinta2); }
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] p { color:var(--tinta); font-weight:600; }
[data-testid="stTabs"] [data-baseweb="tab-highlight"] { background:var(--fuego); height:3px; }

.cifras { display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:1.2rem 1.6rem; margin:.6rem 0 1.1rem 0; }
.cifra { border-top:3px solid var(--tinta); padding-top:.45rem; }
.cifra b { display:block; font-family:Bahnschrift,sans-serif; font-weight:600; font-size:1.9rem; line-height:1.05; }
.cifra span { color:var(--tinta2); font-size:.86rem; line-height:1.3; display:block; margin-top:.15rem; }
.cifra.calor { border-top-color:var(--fuego); }
.tit { font-family:Bahnschrift,sans-serif; font-size:1.15rem; font-weight:600; margin:.2rem 0 .35rem 0; }
.nota { color:var(--tinta2); font-size:.86rem; }

/* Fila principal: panel (mapa / tipos / ranking) + ficha; se apilan en pantallas estrechas */
[data-testid="stHorizontalBlock"]:has(.st-key-izq) { flex-wrap:wrap; row-gap:1.2rem; }
[data-testid="stColumn"]:has(.st-key-izq) { flex:1.4 1 560px !important; min-width:min(560px,100%) !important; }
[data-testid="stColumn"]:has(.st-key-der) { flex:1 1 380px !important; min-width:min(380px,100%) !important; }

/* Ficha */
.ficha { background:#fff; border:1px solid var(--linea); border-radius:8px; padding:1.05rem 1.25rem 1.1rem 1.25rem; }
.ficha-cab { display:flex; justify-content:space-between; align-items:flex-start; gap:1rem; }
.ficha h2 { font-size:1.8rem; font-weight:600; margin:0; padding:0; line-height:1.1; }
.ficha .sub { color:var(--tinta2); font-size:.88rem; margin:.15rem 0 0 0; }
.puesto { text-align:right; white-space:nowrap; }
.puesto b { font-family:Bahnschrift,sans-serif; font-size:2.3rem; font-weight:600; line-height:1; display:block; }
.puesto span { color:var(--tinta2); font-size:.78rem; }
.chips { display:flex; flex-wrap:wrap; gap:.4rem; margin:.7rem 0 .2rem 0; }
.chip { border:1.5px solid var(--tinta); border-radius:999px; padding:.12rem .65rem; font-size:.8rem; font-weight:600; }
.nivel { color:#fff; font-family:Bahnschrift,sans-serif; font-weight:600; font-size:.9rem; padding:.15rem .7rem; border-radius:999px; }
.sec { font-family:Bahnschrift,sans-serif; font-size:.78rem; letter-spacing:.07em; text-transform:uppercase; color:var(--tinta2); margin:1rem 0 .35rem 0; }
.factor { margin:.35rem 0; }
.factor .et { display:flex; justify-content:space-between; font-size:.84rem; }
.factor .et em { font-style:normal; color:var(--tinta2); }
.barra { height:8px; background:#eef0ee; border-radius:4px; margin-top:3px; }
.barra div { height:8px; border-radius:4px; }
.porque { font-size:.93rem; line-height:1.5; }
.accion { border-left:4px solid var(--verde); background:#eef4f0; padding:.65rem .85rem; font-size:.92rem; margin-top:.8rem; line-height:1.45; }
.accion b { display:block; margin-bottom:.2rem; color:var(--verde); }

/* Leyendas del mapa */
.leyenda { display:flex; flex-wrap:wrap; align-items:center; gap:.4rem 1rem; font-size:.8rem; color:var(--tinta2); margin-top:.35rem; }
.leyenda .rampa { width:160px; height:10px; border-radius:2px; background:linear-gradient(90deg,#fff4d6,#ffe066,#fcc419,#f76707,#c92a2a,#5f0f0f); }
.sw { display:inline-block; width:12px; height:12px; border-radius:2px; margin-right:.35rem; vertical-align:-1px; }

/* Cabecera HTML de las gráficas (se ajusta al ancho; Plotly no parte el texto) */
.g-tit { font-family:Bahnschrift,sans-serif; font-size:1.12rem; font-weight:600; line-height:1.25; }
.g-sub { color:var(--tinta2); font-size:.86rem; line-height:1.35; margin:.15rem 0 .1rem 0; }

/* Estadísticas: dos gráficas por fila que pasan a una si no hay ancho */
.st-key-estad [data-testid="stHorizontalBlock"] { flex-wrap:wrap; row-gap:1.6rem; }
.st-key-estad [data-testid="stColumn"] { flex:1 1 520px !important; min-width:min(520px,100%) !important; }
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


def rgb(hex_color, alfa=235):
    return [int(hex_color[i:i + 2], 16) for i in (1, 3, 5)] + [alfa]


def poligonos(geom):
    return geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]


def bbox(geom):
    xs = [p[0] for poly in poligonos(geom) for p in poly[0]]
    ys = [p[1] for poly in poligonos(geom) for p in poly[0]]
    return min(xs), min(ys), max(xs), max(ys)


def centro(geom):
    """Punto para la etiqueta: media de los vértices del anillo exterior más grande."""
    anillo = max((poly[0] for poly in poligonos(geom)), key=len)
    return [sum(p[0] for p in anillo) / len(anillo), sum(p[1] for p in anillo) / len(anillo)]


@st.cache_data
def datos():
    comp = cargar_componentes()
    hist = pd.read_csv(PROC / "historico_municipio.csv", dtype={"cod_ine": str})
    meses = pd.read_csv(PROC / "meses_provincia.csv")
    causas = pd.read_csv(PROC / "causas_aragon.csv")
    ar = pd.read_csv(PROC / "historico_aragon.csv")
    geo = json.loads((PROC / "municipios_aragon.geojson").read_text(encoding="utf-8"))
    cajas = {f["id"]: bbox(f["geometry"]) for f in geo["features"]}
    centros = {f["id"]: centro(f["geometry"]) for f in geo["features"]}
    return comp, hist, meses, causas, ar, geo, cajas, centros


comp, hist, meses, causas, ar, geo, cajas, centros = datos()


@st.cache_data
def validar(w_h, w_r, w_v):
    return validacion_temporal(comp, {"hist": w_h, "riesgo": w_r, "veg": w_v}, h=hist)


def grafica(fig, zoom=False, alto=340, **kw):
    """Título y subtítulo en HTML (se ajustan al ancho) + la figura sin ellos. Ver graficas.para_web."""
    titulo, sub, fig, config = graficas.para_web(fig, zoom=zoom, alto=alto)
    st.markdown(f"<div class='g-tit'>{titulo}</div>" + (f"<div class='g-sub'>{sub}</div>" if sub else ""),
                unsafe_allow_html=True)
    return st.plotly_chart(fig, use_container_width=True, config=config, **kw)


# ---------- Estado ----------
for k, v in zip(("w_h", "w_r", "w_v"), ESCENARIOS["Equilibrado"]):
    st.session_state.setdefault(k, v)
for k, v in (("escenario", "Equilibrado"), ("vista", "Mapa"), ("capa", "Prioridad"), ("panel", "Ficha")):
    st.session_state.setdefault(k, v)


def marcar_personalizado():
    st.session_state.escenario = None


def aplicar_escenario():
    if st.session_state.escenario in ESCENARIOS:
        st.session_state.w_h, st.session_state.w_r, st.session_state.w_v = ESCENARIOS[st.session_state.escenario]


def mantener(clave):
    """Los segmented_control se pueden desmarcar; en vista, capa y panel siempre tiene que haber uno."""
    if st.session_state.get(clave) is None:
        st.session_state[clave] = st.session_state.get(f"_prev_{clave}")


def ir_a(cod):
    """Selecciona un municipio y enseña su ficha."""
    st.session_state.muni = cod
    st.session_state._ir_ficha = True


def mover(paso):
    orden = st.session_state.get("_orden", [])
    if st.session_state.get("muni") in orden:
        i = orden.index(st.session_state.muni) + paso
        st.session_state.muni = orden[min(max(i, 0), len(orden) - 1)]


pesos = {"hist": st.session_state.w_h, "riesgo": st.session_state.w_r, "veg": st.session_state.w_v}
res_total = calcular_indice(comp, pesos)

# ---------- Cabecera y filtros ----------
zonas = (["Todo Aragón"] + [f"Provincia de {p}" for p in ("Huesca", "Teruel", "Zaragoza")]
         + [f"Comarca: {c}" for c in sorted(res_total["comarca"].unique())])
st.markdown("<div class='cab'><h1>¿Dónde prevenir primero?</h1>"
            "<p>Planifica la campaña de prevención de incendios forestales: qué municipios atender primero y por qué.</p></div>",
            unsafe_allow_html=True)
with st.container(key="controles"):
    c_zona, c_esc, c_pes = st.columns([1.3, 2.6, 0.6], vertical_alignment="bottom")
    with c_zona:
        zona = st.selectbox("Tu zona de trabajo", zonas, key="zona")
    with c_esc:
        st.segmented_control("Criterio de prioridad", list(ESCENARIOS), key="escenario", on_change=aplicar_escenario)
    with c_pes:
        with st.popover("Ajustar pesos", use_container_width=True):
            st.slider("Histórico de incendios", 0.0, 1.0, step=0.05, key="w_h", on_change=marcar_personalizado)
            st.slider("Riesgo oficial", 0.0, 1.0, step=0.05, key="w_r", on_change=marcar_personalizado)
            st.slider("Vegetación combustible", 0.0, 1.0, step=0.05, key="w_v", on_change=marcar_personalizado)
            st.caption("Si mueves los pesos a mano, el criterio pasa a ser personalizado.")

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
st.session_state._orden = list(res["cod_ine"])
muni = st.session_state.muni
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

    col_izq, col_der = st.columns([1.4, 1], gap="large")

    # --- Panel izquierdo: mapa, cuatro tipos o ranking ---
    with col_izq, st.container(key="izq"):
        c_vista, c_capa = st.columns([1, 1.25], vertical_alignment="bottom")
        with c_vista:
            vista = st.segmented_control("Ver", VISTAS, key="vista", on_change=mantener, args=("vista",))
        st.session_state._prev_vista = vista

        if vista == "Mapa":
            with c_capa:
                capa = st.segmented_control("Colorear por", CAPAS, key="capa", on_change=mantener, args=("capa",))
            st.session_state._prev_capa = capa
            maxi = max(res_total["indice"].max(), 1e-9)
            feats = []
            for f in geo["features"]:
                if f["id"] not in por_cod.index:
                    continue
                r = por_cod.loc[f["id"]]
                if capa == "Tipo de municipio":
                    relleno = rgb(COLOR_TIPO[r["tipo"]])
                elif capa == "Puntos ciegos":
                    relleno = rgb(COLOR_CIEGO) if r["punto_ciego"] else rgb("#dfe2dc", 210)
                else:
                    relleno = color_rampa(r["indice"] / maxi)
                feats.append({"type": "Feature", "geometry": f["geometry"], "properties": {
                    "cod_ine": f["id"], "municipio": r["municipio"], "comarca": r["comarca"], "puesto": int(r["puesto"]),
                    "nivel": str(r["nivel"]).lower(), "tipo": r["tipo_nombre"],
                    "ciego": " · punto ciego" if r["punto_ciego"] else "", "relleno": relleno}})
            # Encuadre de la zona
            bb = [cajas[c] for c in res["cod_ine"]]
            x0, y0 = min(b[0] for b in bb), min(b[1] for b in bb)
            x1, y1 = max(b[2] for b in bb), max(b[3] for b in bb)
            # Zoom de Web Mercator para que la zona quepa con margen en ~720 x ALTO_PANEL px
            merc = lambda lat: math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))  # noqa: E731
            zoom = min(math.log2(0.88 * 720 * 360 / 512 / max(x1 - x0, 1e-3)),
                       math.log2(0.88 * ALTO_PANEL * 2 * math.pi / 512 / max(merc(y1) - merc(y0), 1e-5)))
            zoom = min(zoom, 10)
            # Nombres sobre el mapa: los primeros de la zona (o los puntos ciegos) + el seleccionado
            if capa == "Puntos ciegos":
                top = res[res["punto_ciego"]].nlargest(8, "hist_n")
                textos = {c: m for c, m in zip(top["cod_ine"], top["municipio"])}
            else:
                top = res.head(10)
                textos = {c: f"{p}. {m}" for c, p, m in zip(top["cod_ine"], top["puesto"], top["municipio"])}
            # El seleccionado primero; luego, en orden, solo los que no se pisan con uno ya puesto (a zoom inicial)
            sel_txt = textos.pop(muni, f"{por_cod.loc[muni, 'puesto']}. {por_cod.loc[muni, 'municipio']}")
            px_lon = 512 * 2 ** zoom / 360
            px_lat = 512 * 2 ** zoom / (2 * math.pi)
            etiquetas, cajas_txt = [], []
            for c, t in [(muni, sel_txt)] + list(textos.items()):
                x, y = centros[c][0] * px_lon, -merc(centros[c][1]) * px_lat
                caja = (x - len(t) * 3.6 - 4, x + len(t) * 3.6 + 4, y - 10, y + 10)
                if any(caja[0] < b[1] and b[0] < caja[1] and caja[2] < b[3] and b[2] < caja[3] for b in cajas_txt):
                    continue
                cajas_txt.append(caja)
                etiquetas.append({"pos": centros[c], "txt": t})
            textos[muni] = sel_txt
            capitales = [{"pos": centros[c], "txt": n} for c, n in CAPITALES.items()
                         if c in por_cod.index and c not in textos]
            # pydeck convierte los textos en funciones salvo que vayan entre comillas: "'auto'" llega como "auto"
            # (juego de caracteres que incluye tildes y ñ).
            texto_comun = dict(get_position="pos", get_text="txt", character_set="'auto'",
                               font_family="'Segoe UI, system-ui, sans-serif'", background=True,
                               get_background_color=[255, 255, 255, 225], background_padding=[5, 2, 5, 2])
            capas_deck = [
                pdk.Layer("GeoJsonLayer", {"type": "FeatureCollection", "features": feats}, id="municipios",
                          pickable=True, stroked=True, filled=True, get_fill_color="properties.relleno",
                          get_line_color=[255, 255, 255, 170], line_width_min_pixels=0.5, auto_highlight=True,
                          highlight_color=[24, 35, 29, 90]),
                pdk.Layer("GeoJsonLayer", {"type": "FeatureCollection",
                          "features": [f for f in geo["features"] if f["id"] == muni]},
                          id="seleccion", stroked=True, filled=False, get_line_color=[24, 35, 29], line_width_min_pixels=3),
                pdk.Layer("TextLayer", capitales, id="capitales", get_size=12, get_color=[91, 102, 95, 255],
                          font_weight=400, **texto_comun),
                pdk.Layer("TextLayer", etiquetas, id="nombres", get_size=12, get_color=[24, 35, 29, 255],
                          font_weight=600, **texto_comun),
            ]
            deck = pdk.Deck(layers=capas_deck, map_style="light_no_labels",
                            views=[pdk.View(type="MapView", controller={"scrollZoom": False, "dragPan": True,
                                                                        "doubleClickZoom": True, "touchZoom": True})],
                            initial_view_state=pdk.ViewState(latitude=(y0 + y1) / 2, longitude=(x0 + x1) / 2,
                                                             zoom=zoom),
                            tooltip={"html": "<b>{municipio}</b><br/>{comarca}<br/>Puesto {puesto} · prioridad {nivel}"
                                             "<br/>{tipo}{ciego}",
                                     "style": {"backgroundColor": "#18231d", "color": "white", "fontSize": "13px"}})
            # La clave lleva el municipio: tras cada clic el mapa se rehace sin selección. Si no, Streamlit deja
            # atenuado todo lo no seleccionado y se pierden los colores de la capa.
            ev = st.pydeck_chart(deck, on_select="rerun", selection_mode="single-object",
                                 key=f"mapa_{zona}_{capa}_{muni}", height=ALTO_PANEL)
            try:
                objs = ev.selection.get("objects", {}).get("municipios", []) if ev else []
                cod_click = (objs[0].get("properties") or objs[0]).get("cod_ine") if objs else None
            except Exception:
                cod_click = None
            if cod_click and cod_click != muni:
                ir_a(cod_click)
                st.rerun()
            if capa == "Tipo de municipio":
                ley = "".join(f"<span><i class='sw' style='background:{COLOR_TIPO[t]}'></i>{TIPOS[t][0]}</span>"
                              for t in COLOR_TIPO)
            elif capa == "Puntos ciegos":
                ley = (f"<span><i class='sw' style='background:{COLOR_CIEGO}'></i>Punto ciego: arde mucho con riesgo "
                       f"oficial bajo ({int(res['punto_ciego'].sum())} en la zona)</span>")
            else:
                ley = "<span>Menor prioridad</span><div class='rampa'></div><span>Mayor prioridad</span>"
            st.markdown(f"<div class='leyenda'>{ley}<span style='margin-left:auto'>Pulsa un municipio para ver su ficha"
                        "</span></div>", unsafe_allow_html=True)

        elif vista == "Cuatro tipos":
            st.markdown("<div class='g-sub' style='margin-top:.2rem'>Dónde ha ardido y dónde el riesgo oficial es alto casi "
                        "no coinciden en Aragón. Cruzarlos dice qué prevención necesita cada municipio. Tamaño: índice. "
                        "Borde negro: punto ciego. Pulsa un punto para ver su ficha.</div>", unsafe_allow_html=True)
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
            s = q[q["cod_ine"] == muni]
            fq.add_trace(go.Scatter(x=s["riesgo_n"], y=s["hist_n"], mode="markers+text", text=s["municipio"],
                                    textposition="top center", hoverinfo="skip", name="",
                                    textfont=dict(size=13, color="#18231d"),
                                    marker=dict(size=22, color="rgba(0,0,0,0)", line=dict(width=2.5, color="#18231d"))))
            fq.add_vline(x=corte_r, line_color="#b8bfba", line_width=1)
            fq.add_hline(y=corte_h, line_color="#b8bfba", line_width=1)
            for x, y, xa, ya, t in [(1, 1, "right", "top", "arde_riesgo"), (0, 1, "left", "top", "arde_sin_riesgo"),
                                    (1, 0, "right", "bottom", "riesgo_sin_arder"), (0, 0, "left", "bottom", "ni_ni")]:
                pista = {"arde_riesgo": "prioridad máxima", "arde_sin_riesgo": "vigilancia y concienciación",
                         "riesgo_sin_arder": "franjas y desbroces", "ni_ni": "no es la primera urgencia"}[t]
                fq.add_annotation(x=x, y=y, xref="x domain", yref="y domain", xanchor=xa, yanchor=ya, showarrow=False,
                                  text=f"<b style='color:{COLOR_TIPO[t] if t != 'ni_ni' else '#5b665f'}'>{TIPOS[t][0]}</b>"
                                       f"<br>{pista}",
                                  align="left" if xa == "left" else "right", font=dict(size=12, color="#5b665f"),
                                  bgcolor="rgba(246,247,245,.85)")
            fq.update_layout(height=ALTO_PANEL - 40, showlegend=False, margin=dict(l=10, r=10, t=10, b=40),
                             xaxis=dict(title="Riesgo oficial del territorio →", range=[-0.03, 1.03],
                                        showticklabels=False),
                             yaxis=dict(title="Histórico de incendios →", range=[-0.03, 1.03], showticklabels=False,
                                        showgrid=False), dragmode=False)
            ev_q = st.plotly_chart(fq, use_container_width=True, on_select="rerun", selection_mode="points",
                                   key=f"cuad_{zona}_{muni}", config={"displayModeBar": False, "doubleClick": False})
            try:
                pts = ev_q.selection.points if ev_q else []
                if pts and pts[0].get("curve_number", 0) == 0:
                    cod_q = q.iloc[pts[0]["point_index"]]["cod_ine"]
                    if cod_q != muni:
                        ir_a(cod_q)
                        st.rerun()
            except Exception:
                pass

        else:  # Ranking
            n_top = min(15, len(res))
            ev_r = grafica(graficas.top_prioridad(res, n=n_top, pesos=pesos), alto=ALTO_PANEL - 60,
                           on_select="rerun", selection_mode="points", key=f"rank_{zona}_{muni}_{pesos}")
            t = res.sort_values("indice", ascending=False).head(n_top)
            por_etiqueta = {f"{i}. {m}": c for i, (m, c) in enumerate(zip(t["municipio"], t["cod_ine"]), 1)}
            try:
                pts = ev_r.selection.points if ev_r else []
                cod_r = por_etiqueta.get(pts[0].get("y")) if pts else None
                if cod_r and cod_r != muni:
                    ir_a(cod_r)
                    st.rerun()
            except Exception:
                pass
            st.markdown("<div class='nota'>Pulsa una barra para ver la ficha del municipio.</div>", unsafe_allow_html=True)

    # --- Panel derecho: ficha o lista ---
    with col_der, st.container(key="der"):
        if st.session_state.pop("_ir_ficha", False):
            st.session_state.panel = "Ficha"
        panel = st.segmented_control("Panel", ["Ficha", "Lista"], key="panel", label_visibility="collapsed",
                                     on_change=mantener, args=("panel",),
                                     format_func=lambda p: "Ficha del municipio" if p == "Ficha" else "Lista de prioridades")
        st.session_state._prev_panel = panel

        if panel == "Ficha":
            m = por_cod.loc[muni]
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
            nivel = str(m["nivel"])
            ciego = (f"<span class='chip' style='border-color:{COLOR_CIEGO};color:{COLOR_CIEGO}'>Punto ciego</span>"
                     if m["punto_ciego"] else "")
            st.markdown(f"""<div class="ficha">
<div class="ficha-cab"><div><h2>{m['municipio']}</h2><div class="sub">{m['comarca']} · provincia de {m['provincia']}</div></div>
<div class="puesto"><b>{m['puesto']}</b><span>de {len(res)} en {nombre_zona}</span></div></div>
<div class="chips"><span class="nivel" style="background:{COLOR_NIVEL[nivel]};color:{'#18231d' if nivel == 'Baja' else '#fff'}">Prioridad {nivel.lower()}</span>
<span class="chip" style="border-color:{COLOR_TIPO[m['tipo']]}">{m['tipo_nombre']}</span>{ciego}</div>
<div class="sec">Qué pesa en su índice ({es(m['indice'], 2)})</div>{barras}
<div class="sec">Por qué está aquí</div><div class="porque">{porque}</div>
<div class="accion"><b>Qué hacer primero</b>{m['accion']}</div>
</div>""", unsafe_allow_html=True)
            hm = hist[hist["cod_ine"] == muni].sort_values("anio")
            fh = go.Figure(go.Bar(x=hm["anio"], y=hm["siniestros"].fillna(0), marker_color="#f76707",
                                  customdata=hm["ha_total"].fillna(0),
                                  hovertemplate="%{x}: %{y} incendios, %{customdata:,.1f} ha<extra></extra>"))
            if hm["ha_total"].fillna(0).max() > 0:
                peor = hm.loc[hm["ha_total"].idxmax()]
                fh.add_annotation(x=peor["anio"], y=peor["siniestros"], text=f"{es(peor['ha_total'])} ha", showarrow=False,
                                  yshift=11, font=dict(size=11, color="#5f0f0f"))
            fh.update_layout(title=dict(text="Incendios por año, 1995–2025"), bargap=0.25,
                             yaxis=dict(title=None, rangemode="tozero"), xaxis=dict(title=None))
            st.write("")
            grafica(fh, alto=170)
            pos = st.session_state._orden.index(muni)
            b1, b2 = st.columns(2)
            b1.button("← Puesto anterior", on_click=mover, args=(-1,), disabled=pos == 0, use_container_width=True)
            b2.button("Puesto siguiente →", on_click=mover, args=(1,), disabled=pos == len(res) - 1,
                      use_container_width=True)
        else:
            lista = res[["puesto", "municipio", "nivel", "indice", "tipo_nombre", "cod_ine"]].copy()
            lista["nivel"] = lista["nivel"].astype(str)
            tabla = (lista.drop(columns="cod_ine").style
                     .map(lambda v: f"background-color:{COLOR_NIVEL[v]};color:{'#18231d' if v == 'Baja' else 'white'}",
                          subset=["nivel"]))
            sel_lista = st.dataframe(
                tabla, hide_index=True, use_container_width=True, height=ALTO_PANEL - 10,
                on_select="rerun", selection_mode="single-row", key=f"lista_{zona}_{muni}_{pesos}",
                column_config={"puesto": st.column_config.NumberColumn("Puesto", width="small"),
                               "municipio": "Municipio", "nivel": st.column_config.TextColumn("Prioridad", width="small"),
                               "indice": st.column_config.ProgressColumn("Índice", min_value=0.0, format="%.2f", width="small",
                                                                         max_value=float(res_total["indice"].max())),
                               "tipo_nombre": "Tipo"})
            filas = sel_lista.selection.rows if sel_lista else []
            if filas:
                cod_l = lista.iloc[filas[0]]["cod_ine"]
                if cod_l != muni:
                    ir_a(cod_l)
                    st.rerun()
            st.download_button(f"Descargar plan de prioridades ({len(res)} municipios)",
                               res[["puesto", "municipio", "comarca", "provincia", "nivel", "indice", "tipo_nombre", "punto_ciego",
                                    "accion", "siniestros_10a", "ha_10a", "pct_riesgo_alto", "pct_forestal"]]
                               .to_csv(index=False).encode("utf-8"),
                               f"plan_prioridades_{zona.replace(' ', '_').replace(':', '')}.csv", "text/csv",
                               use_container_width=True)

    # --- Puntos ciegos ---
    ciegos = res_total[res_total["punto_ciego"]]
    h10 = hist[hist["anio"].between(*ANIOS)].groupby("cod_ine")["siniestros"].sum()
    pct_ciegos = 100 * h10[h10.index.isin(ciegos["cod_ine"])].sum() / h10.sum()
    st.markdown(f"<div class='cifras' style='grid-template-columns:auto 1fr;gap:1.2rem;margin:1.4rem 0 .4rem 0'>"
                f"<div class='cifra calor'><b>{len(ciegos)} puntos ciegos</b></div>"
                f"<div class='porque' style='align-self:center'>Municipios con <b>riesgo oficial bajo</b> que, aun así, "
                f"suman el <b>{es(pct_ciegos)} % de los incendios</b> de Aragón en {ANIOS[0]}–{ANIOS[1]}: "
                f"{', '.join(ciegos.sort_values('hist_n', ascending=False)['municipio'].head(4))}… "
                f"Míralos en el mapa con <b>Colorear por → Puntos ciegos</b> o en <b>Ver → Cuatro tipos</b>.</div></div>",
                unsafe_allow_html=True)

# =====================================================================
with tab_est, st.container(key="estad"):
    # Gráficas G1-G7 de src/graficas.py: las mismas que las PNG de las slides, aquí con la zona y los pesos elegidos.
    terr = prov or "Aragón"  # meses y causas solo existen por provincia
    if zona == "Todo Aragón":
        evo = ar  # total oficial de Aragón (IAEST)
    else:
        evo = (hist[hist["cod_ine"].isin(set(res["cod_ine"]))]
               .groupby(["anio", "provisional"], as_index=False)[["siniestros", "ha_total", "ha_arbolada", "ha_no_arbolada"]]
               .sum(min_count=1))
    f1 = graficas.evolucion_anual(evo)
    if zona != "Todo Aragón":
        f1.update_layout(title_subtitle_text=f1.layout.title.subtitle.text.replace(
            "Aragón,", nombre_zona[:1].upper() + nombre_zona[1:] + ",", 1))
    e1, e2 = st.columns(2, gap="large")
    with e1:
        grafica(f1)
    with e2:
        grafica(graficas.concentracion(res))
    e3, e4 = st.columns(2, gap="large")
    with e3:
        grafica(graficas.estacionalidad(meses, territorio=terr))
    with e4:
        grafica(graficas.top_municipios(res))
    grafica(graficas.causas(causas, territorio=terr), alto=330)
    if zona.startswith("Comarca: "):
        st.caption(f"Meses y causas solo se publican por provincia: se muestra la provincia de {prov}.")
    e5, e6 = st.columns(2, gap="large")
    with e5:
        grafica(graficas.historico_vs_riesgo(res), zoom=True, alto=380)
        st.caption("Arrastra para acercarte; doble clic para volver.")
    with e6:
        grafica(graficas.top_prioridad(res, pesos=pesos), alto=380)
    st.caption(graficas.PIE)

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
                text=dv["valor"].round(0).astype(int).astype(str) + " %",
                color_discrete_map={"Incendios": "#fcc419", "Hectáreas quemadas": "#c92a2a"},
                category_orders={"ranking": ["Criterio actual", "Solo histórico", "Solo riesgo oficial", "Al azar"]})
    fv.add_vline(x=20, line_dash="dot", line_color="#5b665f")
    fv.update_layout(title=f"El 20 % señalado concentró el {va['Hectáreas quemadas']:.0f} % de las hectáreas quemadas en 2024–2025",
                     xaxis_title="% de lo ocurrido en 2024–2025", yaxis_title=None,
                     legend=dict(y=1.02, yanchor="bottom", title_text=""))
    grafica(fv, alto=320)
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
