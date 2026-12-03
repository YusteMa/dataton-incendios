"""Gráficas de "¿Dónde prevenir primero?" como FUNCIONES que devuelven figuras de Plotly.

Cada función recibe DataFrames ya leídos (y quizá ya filtrados por zona: Aragón, una provincia o
una comarca, con las mismas columnas que los CSV) y devuelve un go.Figure. Número de municipios,
porcentajes y títulos salen siempre de los datos recibidos.
Estilo: el común de src/estilo.py (plantilla "incendios"); aquí no se definen colores ni fuentes.

En la app (Streamlit):
    import graficas
    st.plotly_chart(graficas.historico_vs_riesgo(indice), use_container_width=True, config=graficas.CONFIG)

Funciones (CSV de data/processed/ que recibe cada una):
    evolucion_anual(ar)                          historico_aragon.csv   G1
    estacionalidad(meses, territorio="Aragón")   meses_provincia.csv    G2
    causas(causas, territorio="Aragón")          causas_aragon.csv      G3
    concentracion(indice)                        indice_prioridad.csv   G4
    top_municipios(indice, n=15)                 indice_prioridad.csv   G5
    historico_vs_riesgo(indice)                  indice_prioridad.csv   G6 (la más importante)
    top_prioridad(indice, n=10, pesos=...)       indice_prioridad.csv   G7 (desglose del índice)

Vocabulario: en lo que se ve se dice "incendios" (incluye conatos de menos de 1 ha; lo avisa el pie).
"""
import math

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

import estilo

ALTO = 420
TOP = 84  # margen superior: título + subtítulo
TERRITORIOS = ["Aragón", "Huesca", "Teruel", "Zaragoza"]
NEG = "Negligencias y accidentes"
PIE = estilo.PIE + " · «Incendios» incluye conatos (<1 ha)"
PESOS = {"hist": 0.4, "riesgo": 0.4, "veg": 0.2}

# Config recomendada para st.plotly_chart(..., config=CONFIG)
CONFIG = {
    "displaylogo": False,
    "locale": "es",
    "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"],
    "toImageButtonOptions": {"format": "png", "width": 1920, "height": 1080, "scale": 1},
}


# ------------------------------------------------------------------ utilidades
def _num(x, dec=0):
    """1234.5 -> '1.234,5' (formato español)."""
    s = f"{x:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def _rgba(hex_color, alpha):
    h = hex_color.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{alpha})"


def _corto(comarca):
    return str(comarca).split(" / ")[0]


def _zona(d):
    """Nombre de la zona que cubren los datos del índice: Aragón, una provincia o una comarca."""
    provs = d.provincia.dropna().unique()
    if len(provs) > 1:
        return "Aragón"
    if d.comarca.nunique() == 1:
        return _corto(d.comarca.iloc[0])
    return provs[0] if len(provs) else "la zona"


def _territorios_indice(d):
    """[(nombre, subconjunto)]: Aragón + cada provincia si hay varias; si no, solo la zona recibida."""
    provs = [p for p in TERRITORIOS if p in set(d.provincia.dropna())]
    if len(provs) > 1:
        return [("Aragón", d)] + [(p, d[d.provincia == p]) for p in provs]
    return [(_zona(d), d)]


def _territorios_tabla(df, territorio):
    """Territorios presentes en meses/causas, con `territorio` primero (si está)."""
    presentes = [t for t in TERRITORIOS if t in set(df.territorio)]
    presentes += sorted(set(df.territorio) - set(presentes))
    if territorio in presentes:
        presentes.remove(territorio)
        presentes.insert(0, territorio)
    return presentes


def ajustar_alto(fig, alto=ALTO):
    """Altura, márgenes y pie de fuente pegado al eje X. exportar.py lo reutiliza para el PNG."""
    meta = fig.layout.meta or {}
    hueco = 64 if meta.get("eje_x") else 32  # px que ocupan las etiquetas (y el título) del eje X
    fig.update_layout(height=alto, margin=dict(t=meta.get("top", TOP), b=hueco + 20))
    for a in fig.layout.annotations:
        if a.text == PIE:
            a.update(y=0, yanchor="top", yshift=-hueco)
    return fig


def _base(fig, titulo, subtitulo, eje_x_titulo=False, leyenda=False, top=TOP):
    fig.update_layout(
        title=dict(text=f"<b>{titulo}</b>",
                   subtitle=dict(text=subtitulo, font=dict(size=13, color=estilo.TINTA_2))),
        showlegend=leyenda,
        meta=dict(eje_x=eje_x_titulo, top=top),
    )
    estilo.pie_fuente(fig, PIE)
    return ajustar_alto(fig, ALTO)


def _menu(botones, x=1.0, xanchor="right"):
    return [dict(buttons=botones, direction="down", x=x, xanchor=xanchor, y=1.0, yanchor="bottom",
                 showactive=True, bgcolor="white", bordercolor=estilo.REJILLA,
                 font=dict(size=12), pad=dict(r=4, t=2, b=2, l=4))]


def _solape(a, b):
    return max(0, min(a[1], b[1]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[2], b[2]))


def _colocar(puntos, evitar, xr, yr, ancho=560, alto=250):
    """Coloca etiquetas sin que se pisen: para cada punto prueba varias posiciones (en px) y se queda
    con la primera que no choca con etiquetas ya puestas, puntos etiquetados ni cajas a evitar.
    Calculado para el tamaño de la app; a mayor tamaño (PNG) las cajas quedan aún más separadas.
    puntos: [(x, y, texto)]; evitar: [(x0, x1, y0, y1)] en unidades de datos. Devuelve [(ax, ay)]."""
    kx, ky = (xr[1] - xr[0]) / ancho, (yr[1] - yr[0]) / alto
    candidatas = [(0, -24), (0, 24), (-65, -22), (65, -22), (-65, 22), (65, 22), (-90, 0), (90, 0),
                  (0, -46), (-85, -42), (85, -42), (0, 46), (-85, 42), (85, 42)]
    cajas = list(evitar) + [(x - 7 * kx, x + 7 * kx, y - 7 * ky, y + 7 * ky) for x, y, _ in puntos]
    salida = []
    for x, y, texto in puntos:
        w, h = (len(texto) * 6.3 + 10) * kx / 2, 9 * ky
        mejor, coste_min = candidatas[0], math.inf
        for ax, ay in candidatas:
            cx, cy = x + ax * kx, y - ay * ky
            caja = (cx - w, cx + w, cy - h, cy + h)
            fuera = caja[0] < xr[0] or caja[1] > xr[1] or caja[2] < yr[0] or caja[3] > yr[1]
            coste = sum(_solape(caja, c) for c in cajas) + (1.0 if fuera else 0.0)
            if coste < coste_min:
                mejor, coste_min = (ax, ay), coste
            if coste == 0:
                break
        ax, ay = mejor
        cx, cy = x + ax * kx, y - ay * ky
        cajas.append((cx - w, cx + w, cy - h, cy + h))
        salida.append(mejor)
    return salida


# ------------------------------------------------------------------ G1
def evolucion_anual(ar: pd.DataFrame) -> go.Figure:
    h = ar.sort_values("anio").copy()
    top3 = h.nlargest(3, "ha_total")
    pct3 = top3.ha_total.sum() / h.ha_total.sum() * 100
    anios3 = ", ".join(str(int(a)) for a in sorted(top3.anio))
    peor = h.loc[h.ha_total.idxmax()]
    sin_desglose = (h.ha_arbolada.fillna(0) == 0) & (h.ha_no_arbolada.fillna(0) == 0)
    h["desglose"] = [
        "<br>· sin desglose" if sd else f"<br>· arbolada: {_num(a)} ha<br>· no arbolada: {_num(n)} ha"
        for sd, a, n in zip(sin_desglose, h.ha_arbolada.fillna(0), h.ha_no_arbolada.fillna(0))]

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    for prov, color in ((False, estilo.NEUTRO), (True, estilo.ESCALA[1])):
        d = h[h.provisional == prov]
        if d.empty:
            continue
        fig.add_bar(x=d.anio, y=d.siniestros, name="Incendios", marker_color=color, secondary_y=False,
                    hovertemplate="Incendios: <b>%{y:,.0f}</b>" + (" (provisional)" if prov else "") + "<extra></extra>")
    fig.add_scatter(x=h.anio, y=h.ha_total, name="Hectáreas quemadas", mode="lines+markers",
                    line=dict(color=estilo.ACENTO, width=2.5), marker=dict(size=5), secondary_y=True,
                    customdata=h.desglose,
                    hovertemplate="Hectáreas: <b>%{y:,.0f} ha</b>%{customdata}<extra></extra>")
    fig.add_annotation(x=peor.anio, y=peor.ha_total, yref="y2", showarrow=True, arrowhead=0, ax=-70, ay=8,
                       arrowcolor=estilo.ACENTO_OSCURO, font=dict(size=12, color=estilo.ACENTO_OSCURO),
                       text=f"<b>{int(peor.anio)}: {_num(peor.ha_total)} ha</b>", bgcolor="rgba(255,255,255,0.85)")
    for a in h[h.siniestros.isna()].anio:
        fig.add_annotation(x=a, y=0, text="sin dato", showarrow=False, yanchor="bottom", textangle=-90,
                           font=dict(size=10, color=estilo.TINTA_2))
    _base(fig, f"Tres años ({anios3}) suman el {_num(pct3)} % de lo quemado",
          f"Aragón, {int(h.anio.min())}-{int(h.anio.max())}. "
          f"<span style='color:{estilo.NEUTRO}'>■</span> incendios "
          f"<span style='color:{estilo.ESCALA[1]}'>■</span> provisional "
          f"<span style='color:{estilo.ACENTO}'>━</span> hectáreas quemadas")
    fig.update_layout(hovermode="x unified", bargap=0.25)
    fig.update_xaxes(dtick=5)
    y2max = max(5000, -(-h.ha_total.max() * 1.1 // 5000) * 5000)
    fig.update_yaxes(title_text="Incendios", secondary_y=False, range=[0, h.siniestros.max() * 1.15])
    fig.update_yaxes(title_text="Hectáreas", secondary_y=True, showgrid=False, tickformat=",.0f",
                     range=[0, y2max], dtick=5000, color=estilo.ACENTO)
    return fig


# ------------------------------------------------------------------ G2
def _titulo_meses(pct):
    ver, fm = pct.loc[[6, 7, 8]].sum(), pct.loc[[2, 3]].sum()
    if fm >= 15:
        return f"Dos picos: verano ({_num(ver)} %) y febrero-marzo ({_num(fm)} %)"
    return f"El verano concentra el {_num(ver)} % de los incendios"


def estacionalidad(meses: pd.DataFrame, territorio: str = "Aragón") -> go.Figure:
    m = meses[meses.indicador.str.strip() == "Número de siniestros"]
    terrs = _territorios_tabla(m, territorio)
    nombres = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
    fig = go.Figure()
    botones, titulos = [], []
    for i, terr in enumerate(terrs):
        s = m[m.territorio == terr].groupby("n_mes").valor.sum().reindex(range(1, 13), fill_value=0)
        pct = s / max(s.sum(), 1) * 100
        titulos.append(_titulo_meses(pct))
        colores = [estilo.ACENTO_OSCURO if k in (6, 7, 8) else estilo.ACENTO if k in (2, 3) else estilo.NEUTRO
                   for k in s.index]
        fig.add_bar(x=nombres, y=pct.values, marker_color=colores, visible=(i == 0), name=terr,
                    customdata=s.values, text=[f"{_num(v)} %" for v in pct.values], textposition="outside",
                    cliponaxis=False, textfont=dict(size=11, color=estilo.TINTA_2),
                    hovertemplate="<b>%{x}</b> · " + terr +
                                  "<br>%{y:.1f} % de los incendios<br>%{customdata:,.0f} incendios<extra></extra>")
        botones.append(dict(label=terr, method="update",
                            args=[{"visible": [j == i for j in range(len(terrs))]},
                                  {"title.text": f"<b>{titulos[i]}</b>"}]))
    _base(fig, titulos[0],
          f"% de incendios por mes, {int(m.anio.min())}-{int(m.anio.max())}. "
          f"<span style='color:{estilo.ACENTO_OSCURO}'>■</span> verano "
          f"<span style='color:{estilo.ACENTO}'>■</span> quemas de fin de invierno")
    if len(terrs) > 1:
        fig.update_layout(updatemenus=_menu(botones))
    fig.update_layout(bargap=0.2)
    fig.update_yaxes(ticksuffix=" %", rangemode="tozero")
    return fig


# ------------------------------------------------------------------ G3
_CAUSA_ART = {"Rayo": "el rayo", "Intencionado": "los intencionados", "Desconocida": "causa desconocida",
              "Reproducido": "los reproducidos"}


def _titulo_causas(c):
    g = c.groupby("grupo").siniestros.sum()
    pg = g / max(g.sum(), 1) * 100
    primera = pg.idxmax()
    p_neg = pg.get(NEG, 0)
    if primera == NEG:
        sub = c[c.grupo == NEG].groupby("subgrupo").siniestros.sum().idxmax().split(" y ")[0].lower()
        cab = ("La mitad son negligencias" if 45 <= p_neg <= 55 else
               "Más de la mitad son negligencias" if p_neg > 55 else "Las negligencias, primera causa")
        return f"{cab} ({_num(p_neg)} %), sobre todo {sub}"
    art = _CAUSA_ART.get(primera, primera.lower())
    return f"Primera causa: {art} ({_num(pg[primera])} %), por delante de las negligencias ({_num(p_neg)} %)"


def causas(causas: pd.DataFrame, territorio: str = "Aragón") -> go.Figure:
    terrs = _territorios_tabla(causas, territorio)
    fig = make_subplots(rows=1, cols=2, horizontal_spacing=0.30,
                        subplot_titles=("% del total de incendios", "Dentro de las negligencias"))
    botones = []
    n = len(terrs)
    max_g = max_n = 1
    for i, terr in enumerate(terrs):
        c = causas[causas.territorio == terr]
        g = c.groupby("grupo").siniestros.sum().sort_values()
        neg = c[c.grupo == NEG].groupby("subgrupo").siniestros.sum().sort_values()
        pg, pn = g / max(g.sum(), 1) * 100, neg / max(neg.sum(), 1) * 100
        primera = g.index[-1] if len(g) else None
        max_g, max_n = max(max_g, pg.max() if len(pg) else 0), max(max_n, pn.max() if len(pn) else 0)
        fig.add_bar(y=g.index, x=pg, orientation="h", visible=(i == 0), customdata=g.values,
                    marker_color=[estilo.ACENTO if k == primera else estilo.NEUTRO for k in g.index],
                    text=[f"{_num(v, 1)} %" for v in pg], textposition="outside", cliponaxis=False,
                    hovertemplate="<b>%{y}</b><br>%{x:.1f} % · %{customdata:,.0f} incendios<extra>" + terr + "</extra>",
                    row=1, col=1)
        fig.add_bar(y=neg.index, x=pn, orientation="h", visible=(i == 0), customdata=neg.values,
                    marker_color=[estilo.ACENTO_OSCURO if k == neg.index[-1] else estilo.ACENTO_CLARO for k in neg.index],
                    text=[f"{_num(v, 1)} %" for v in pn], textposition="outside", cliponaxis=False,
                    hovertemplate="<b>%{y}</b><br>%{x:.1f} % de las negligencias · %{customdata:,.0f} incendios"
                                  "<extra>" + terr + "</extra>",
                    row=1, col=2)
        vis = [False] * (2 * n)
        vis[2 * i] = vis[2 * i + 1] = True
        botones.append(dict(label=terr, method="update",
                            args=[{"visible": vis}, {"title.text": f"<b>{_titulo_causas(c)}</b>"}]))
    _base(fig, _titulo_causas(causas[causas.territorio == terrs[0]]),
          f"Incendios por causa, {int(causas.anio.min())}-{int(causas.anio.max())}", top=TOP + 26)
    if n > 1:  # entre los dos paneles, para no tapar sus títulos
        fig.update_layout(updatemenus=_menu(botones, x=fig.layout.xaxis2.domain[0] - 0.03))
    fig.update_xaxes(showticklabels=False, showgrid=False, showline=False, ticks="")
    fig.update_xaxes(range=[0, max_g * 1.3], row=1, col=1)  # hueco para la cifra a la derecha de la barra
    fig.update_xaxes(range=[0, max_n * 1.3], row=1, col=2)
    fig.update_yaxes(ticks="", tickfont=dict(size=12))
    for a in fig.layout.annotations:
        if a.text in ("% del total de incendios", "Dentro de las negligencias"):
            dom = fig.layout.xaxis.domain if a.text.startswith("%") else fig.layout.xaxis2.domain
            a.update(font=dict(size=13, color=estilo.TINTA_2), x=dom[0], xanchor="left")
    return fig


# ------------------------------------------------------------------ G4
def concentracion(indice: pd.DataFrame) -> go.Figure:
    zona = _zona(indice)
    d = indice.assign(siniestros_10a=indice.siniestros_10a.fillna(0))
    d = d.sort_values("siniestros_10a", ascending=False).reset_index(drop=True)
    n = len(d)
    total = max(d.siniestros_10a.sum(), 1)
    d["pct_mun"] = (d.index + 1) / n * 100
    d["acum"] = d.siniestros_10a.cumsum() / total * 100
    d["pos"] = d.index + 1
    k50 = min(int((d.acum < 50).sum()), n - 1)

    fig = go.Figure()
    fig.add_scatter(x=[0, 100], y=[0, 100], mode="lines", name="Reparto igualitario",
                    line=dict(color=estilo.NEUTRO, dash="dash", width=1.5), hoverinfo="skip")
    fig.add_scatter(x=[0] + list(d.pct_mun), y=[0] + list(d.acum), mode="lines", name=f"Municipios de {zona}",
                    fill="tozeroy", fillcolor=_rgba(estilo.ACENTO_CLARO, 0.25), line=dict(color=estilo.ACENTO, width=3),
                    customdata=[[None] * 4] + d[["municipio", "comarca", "siniestros_10a", "pos"]].values.tolist(),
                    hovertemplate="<b>%{customdata[3]}.º %{customdata[0]}</b> (%{customdata[1]})"
                                  "<br>%{customdata[2]:,.0f} incendios en 10 años"
                                  "<br>Los %{customdata[3]} primeros: <b>%{x:.1f} %</b> de los municipios"
                                  " y <b>%{y:.1f} %</b> de los incendios<extra></extra>")
    for obj, color in ((50, estilo.ACENTO), (80, estilo.ACENTO_OSCURO)):
        k = min(int((d.acum < obj).sum()), n - 1)
        x, y = d.pct_mun[k], d.acum[k]
        for x0, x1, y0, y1 in ((x, x, 0, y), (0, x, y, y)):
            fig.add_shape(type="line", x0=x0, x1=x1, y0=y0, y1=y1, line=dict(color=color, dash="dot", width=1.5))
        fig.add_annotation(x=x, y=y, showarrow=True, arrowhead=0, arrowcolor=color, ax=110, ay=22, align="left",
                           text=f"<b>{_num(x)} % de los municipios ({k + 1})<br>= {obj} % de los incendios</b>",
                           font=dict(size=12, color=color), bgcolor="rgba(255,255,255,0.85)")
    _base(fig, f"El {_num(d.pct_mun[k50])} % de los municipios concentra la mitad de los incendios",
          f"% acumulado de incendios (10 años) frente al % de municipios de {zona} ({n}), de más a menos",
          eje_x_titulo=True, leyenda=True)
    fig.update_layout(hovermode="closest",
                      legend=dict(orientation="v", x=0.98, xanchor="right", y=0.04, yanchor="bottom"))
    fig.update_xaxes(title_text="% de municipios", ticksuffix=" %", range=[0, 100])
    fig.update_yaxes(ticksuffix=" %", range=[0, 103])
    return fig


# ------------------------------------------------------------------ G5
def top_municipios(indice: pd.DataFrame, n: int = 15) -> go.Figure:
    terrs = _territorios_indice(indice)
    fig = go.Figure()
    botones, titulos = [], []
    for i, (terr, d) in enumerate(terrs):
        t = d.sort_values("siniestros_10a", ascending=False).head(n).iloc[::-1]
        pct = t.siniestros_10a.sum() / max(d.siniestros_10a.sum(), 1) * 100
        etiquetas = [f"{m} <span style='color:{estilo.TINTA_2}'>({_corto(c)})</span>"
                     for m, c in zip(t.municipio, t.comarca)]
        fig.add_bar(y=etiquetas, x=t.siniestros_10a, orientation="h", visible=(i == 0), marker_color=estilo.ACENTO,
                    text=t.siniestros_10a.map(_num), textposition="outside", cliponaxis=False,
                    textfont=dict(size=11, color=estilo.TINTA_2),
                    customdata=t[["municipio", "comarca", "ha_10a", "ranking", "nivel"]],
                    hovertemplate="<b>%{customdata[0]}</b> · %{customdata[1]}"
                                  "<br>%{x:,.0f} incendios · %{customdata[2]:,.0f} ha en 10 años"
                                  "<br>Prioridad <b>%{customdata[4]}</b> (puesto %{customdata[3]} en Aragón)<extra></extra>")
        de = "" if terr == "Aragón" else f" de {terr}"
        titulos.append(f"{len(t)} municipios suman el {_num(pct)} % de los incendios{de}")
        botones.append(dict(label=terr, method="update",
                            args=[{"visible": [j == i for j in range(len(terrs))]},
                                  {"title.text": f"<b>{titulos[i]}</b>"}]))
    _base(fig, titulos[0], "Los municipios con más incendios en 10 años (comarca entre paréntesis)")
    if len(terrs) > 1:
        fig.update_layout(updatemenus=_menu(botones))
    fig.update_layout(bargap=0.25)
    fig.update_xaxes(showgrid=False, showticklabels=False, ticks="", showline=False)
    fig.update_yaxes(ticks="", tickfont=dict(size=11), showgrid=False)
    return fig


# ------------------------------------------------------------------ G6
def _titulo_rho(rho):
    if rho != rho or rho < 0.2:  # NaN o correlación débil
        return "Donde más arde no es donde el riesgo oficial es mayor"
    if rho < 0.5:
        return "Lo que arde y el riesgo oficial coinciden solo en parte"
    return "Donde más arde, el riesgo oficial también es mayor"


def historico_vs_riesgo(indice: pd.DataFrame) -> go.Figure:
    d = indice.assign(pct_forestal=indice.pct_forestal.fillna(0), comarca_c=indice.comarca.map(_corto))
    terrs = _territorios_indice(d)
    xr, yr = [-0.03, 1.1], [-0.03, 1.05]
    kx, ky = (xr[1] - xr[0]) / 560, (yr[1] - yr[0]) / 250
    caja_rho = (xr[0], xr[0] + 200 * kx, yr[1] - 46 * ky, yr[1])  # recuadro de Spearman, arriba a la izquierda
    fig = go.Figure()
    grupos, titulos = [], []
    for i, (terr, s) in enumerate(terrs):
        s = s.sort_values("indice")
        # puesto dentro de la zona mostrada (como G7 y la lista de la app); el hover da el de Aragón
        s = s.assign(pos=s.indice.rank(ascending=False, method="min").astype(int))
        fig.add_scatter(
            x=s.riesgo_n, y=s.hist_n, mode="markers", visible=(i == 0), name=terr,
            marker=dict(color=s.indice, coloraxis="coloraxis", size=4 + s.pct_forestal * 0.13,
                        line=dict(color="white", width=0.5), opacity=0.9),
            customdata=s[["municipio", "comarca_c", "provincia", "ranking", "nivel", "siniestros_10a", "ha_10a",
                          "pct_riesgo_alto", "pct_forestal", "indice", "accion"]],
            hovertemplate="<b>%{customdata[0]}</b> · %{customdata[1]} (%{customdata[2]})"
                          "<br>Prioridad <b>%{customdata[4]}</b> · puesto %{customdata[3]} en Aragón · índice %{customdata[9]:.2f}"
                          "<br>Incendios en 10 años: %{customdata[5]:,.0f} · %{customdata[6]:,.0f} ha"
                          "<br>Riesgo alto: %{customdata[7]:.0f} % del término · forestal: %{customdata[8]:.0f} %"
                          "<br><i>%{customdata[10]}</i><extra></extra>")
        rho = s[["hist_n", "riesgo_n"]].corr(method="spearman").iloc[0, 1] if len(s) > 2 else float("nan")
        titulos.append(_titulo_rho(rho))
        idx = [len(fig.layout.annotations)]
        fig.add_annotation(xref="paper", yref="paper", x=0.01, y=0.99, xanchor="left", yanchor="top", showarrow=False,
                           align="left", visible=(i == 0),
                           text=("Correlación de Spearman<br>histórico ~ riesgo: <b>ρ = "
                                 + ("n/d" if rho != rho else _num(rho, 2).replace("-", "−")) + "</b>"),
                           bgcolor="white", bordercolor=estilo.ACENTO_CLARO, borderwidth=1, borderpad=6,
                           font=dict(size=12))
        # etiquetas: los 8 primeros de la zona + el que más arde fuera de ellos (p. ej. Luna)
        top = s.nsmallest(8, "ranking")
        puntos = [(r.riesgo_n, r.hist_n, f"{int(r.pos)}. {r.municipio}") for r in top.itertuples()]
        resto = s.drop(top.index)
        if len(resto) and resto.hist_n.max() >= 0.6:
            o = resto.loc[resto.hist_n.idxmax()]
            # Misma definición que la app (src/indice.py): punto ciego = histórico alto y riesgo oficial bajo
            if bool(o.get("punto_ciego", False)):
                extra = " · arde mucho, riesgo oficial bajo (punto ciego)"
            elif o.riesgo_n < 0.6:
                extra = " · arde mucho, riesgo medio"
            else:
                extra = ""
            puntos.append((o.riesgo_n, o.hist_n, f"{int(o.pos)}. {o.municipio}{extra}"))
        for (x, y, texto), (ax, ay) in zip(puntos, _colocar(puntos, [caja_rho], xr, yr)):
            idx.append(len(fig.layout.annotations))
            fig.add_annotation(x=x, y=y, text=f"<b>{texto}</b>", showarrow=True, arrowhead=0, arrowwidth=1,
                               arrowcolor=estilo.TINTA_2, ax=ax, ay=ay, visible=(i == 0),
                               font=dict(size=11, color=estilo.ACENTO_OSCURO), bgcolor="rgba(255,255,255,0.85)")
        grupos.append(idx)
    todas = [k for g in grupos for k in g]
    botones = []
    for i, (terr, _) in enumerate(terrs):
        rel = {"title.text": f"<b>{titulos[i]}</b>"}
        rel.update({f"annotations[{k}].visible": k in grupos[i] for k in todas})
        botones.append(dict(label=terr, method="update",
                            args=[{"visible": [j == i for j in range(len(terrs))]}, rel]))
    _base(fig, titulos[0], f"{len(d)} municipios · color: índice de prioridad · tamaño: % de superficie forestal",
          eje_x_titulo=True)
    if len(terrs) > 1:
        fig.update_layout(updatemenus=_menu(botones))
    fig.update_layout(hovermode="closest",
                      coloraxis=dict(colorscale=estilo.ESCALA, cmin=0, cmax=float(d.indice.max()),
                                     colorbar=dict(title=dict(text="Índice", font=dict(size=12)),
                                                   thickness=10, len=0.8, outlinewidth=0, tickformat=".1f")))
    fig.update_xaxes(title_text="Riesgo oficial (0-1)", range=xr, tickvals=[0, 0.25, 0.5, 0.75, 1],
                     showgrid=True, gridcolor=estilo.REJILLA, tickformat=".2f")
    fig.update_yaxes(title_text="Histórico de incendios (0-1)", range=yr, tickformat=".2f")
    return fig


# ------------------------------------------------------------------ G7
_FACTORES = (("hist", "hist_n", "Histórico", "el histórico"),
             ("riesgo", "riesgo_n", "Riesgo", "el riesgo"),
             ("veg", "veg_n", "Vegetación", "la vegetación"))


def top_prioridad(indice: pd.DataFrame, n: int = 10, pesos: dict | None = None) -> go.Figure:
    pesos = {**PESOS, **(pesos or {})}
    suma = sum(max(pesos[k], 0) for k, *_ in _FACTORES) or 1
    w = {k: max(pesos[k], 0) / suma for k, *_ in _FACTORES}  # normalizados para que sumen 1
    d = indice.assign(**{f"c_{k}": w[k] * indice[col].fillna(0) for k, col, *_ in _FACTORES})
    d["ind"] = sum(d[f"c_{k}"] for k, *_ in _FACTORES)
    t = d.sort_values("ind", ascending=False).head(n)
    t = t.assign(pos=range(1, len(t) + 1)).iloc[::-1]
    etiquetas = [f"{p}. {m}" for p, m in zip(t.pos, t.municipio)]
    fig = go.Figure()
    for k, col, nombre, _ in _FACTORES:
        fig.add_bar(y=etiquetas, x=t[f"c_{k}"], orientation="h", name=nombre,
                    marker_color=estilo.COLORES_FACTOR[nombre], customdata=t[[col]].assign(m=t.municipio),
                    hovertemplate="<b>%{customdata[1]}</b><br>" + nombre +
                                  f" (peso {_num(w[k] * 100)} %): " +
                                  "%{x:.2f} puntos · valor normalizado %{customdata[0]:.2f}<extra></extra>")
    fig.add_scatter(y=etiquetas, x=t.ind, mode="text", text=[f"  <b>{_num(v, 2)}</b>" for v in t.ind],
                    textposition="middle right", textfont=dict(size=11), showlegend=False, hoverinfo="skip")
    aporte = {k: t[f"c_{k}"].sum() for k, *_ in _FACTORES}
    dom = max(aporte, key=aporte.get)
    dom_txt = next(txt for k, _, _, txt in _FACTORES if k == dom)
    lider = t.iloc[-1].municipio if len(t) else "-"
    leyenda = " ".join(f"<span style='color:{estilo.COLORES_FACTOR[nombre]}'>■</span> {nombre.lower()} ({_num(w[k] * 100)} %)"
                       for k, _, nombre, _ in _FACTORES)
    _base(fig, f"{lider} lidera; en el top {len(t)} pesa sobre todo {dom_txt}",
          f"Índice de prioridad en {_zona(indice)} = suma ponderada: {leyenda}")
    fig.update_layout(barmode="stack", bargap=0.3)
    fig.update_xaxes(range=[0, float(t.ind.max() if len(t) else 1) * 1.12], showgrid=True,
                     gridcolor=estilo.REJILLA, tickformat=".1f")
    fig.update_yaxes(ticks="", tickfont=dict(size=11))
    return fig


# ------------------------------------------------------------------ versión web
def _sin_negrita(texto):
    return (texto or "").replace("<b>", "").replace("</b>", "")


def para_web(fig: go.Figure, zoom: bool = False, alto: int = 340):
    """Adapta una figura a la app. Plotly no parte el texto en líneas, así que en pantallas estrechas
    (o con el zoom del navegador) el título, el subtítulo y la fuente se cortaban. Aquí se sacan de
    la figura para escribirlos en HTML, que sí se ajusta al ancho. También se quitan los menús
    desplegables (la zona ya se elige en la app) y, salvo con zoom=True, se bloquea el zoom.
    Devuelve (titulo, subtitulo, fig, config). Las PNG de las slides no pasan por aquí."""
    fig = go.Figure(fig)
    titulo = _sin_negrita(fig.layout.title.text)
    subtitulo = fig.layout.title.subtitle.text or ""
    meta = fig.layout.meta or {}
    arriba = 30 if any(a.text in ("% del total de incendios", "Dentro de las negligencias")
                       for a in fig.layout.annotations) else 12
    fig.layout.updatemenus = ()  # update_layout(updatemenus=[]) no los borra
    fig.update_layout(title=dict(text=None, subtitle=dict(text=None)), height=alto,
                      margin=dict(t=arriba, b=(64 if meta.get("eje_x") else 32) + 4, l=10, r=10))
    fig.layout.annotations = [a for a in fig.layout.annotations if a.text != PIE]
    if zoom:
        # las marcas fijas (0, 0,25…) dejaban el eje casi sin referencias al acercarse
        fig.update_xaxes(tickvals=None, tickmode="auto", nticks=7)
        fig.update_yaxes(tickvals=None, tickmode="auto", nticks=7)
        config = {**CONFIG, "displayModeBar": "hover"}
    else:
        # dragmode=False (y no fixedrange): arrastrar no hace zoom, pero pulsar un punto o barra sigue
        # seleccionándolo. Con fixedrange Plotly no emite la selección y Streamlit no se entera del clic.
        fig.update_layout(dragmode=False)
        config = {**CONFIG, "displayModeBar": False, "doubleClick": False}
    return titulo, subtitulo, fig, config


FUNCIONES = {
    "G1_evolucion_anual": ("historico_aragon", evolucion_anual),
    "G2_estacionalidad": ("meses_provincia", estacionalidad),
    "G3_causas": ("causas_aragon", causas),
    "G4_concentracion": ("indice_prioridad", concentracion),
    "G5_top_municipios": ("indice_prioridad", top_municipios),
    "G6_historico_vs_riesgo": ("indice_prioridad", historico_vs_riesgo),
    "G7_top_prioridad": ("indice_prioridad", top_prioridad),
}
