"""Estilo visual común para TODAS las gráficas (app y slides).

Uso:
    import estilo            # registra la plantilla "incendios" y la deja por defecto
    fig = px.bar(...)        # ya sale con el estilo
    estilo.pie_fuente(fig)   # añade la línea de fuente abajo a la izquierda
"""
import plotly.graph_objects as go
import plotly.io as pio

# Paleta
TINTA = "#1f1a17"        # texto principal
TINTA_2 = "#6b625c"      # texto secundario
REJILLA = "#ece7e3"
FONDO = "#ffffff"
ACENTO = "#d9480f"       # naranja fuego (color principal de datos)
ACENTO_OSCURO = "#7a2e0b"
ACENTO_CLARO = "#f4a36b"
NEUTRO = "#b8aea6"       # contexto / comparaciones
VERDE = "#2f7d4f"        # vegetación
ESCALA = ["#fff4e6", "#ffd8a8", "#ffa94d", "#f76707", "#d9480f", "#7a2e0b"]  # secuencial índice
COLORES_FACTOR = {"Histórico": ACENTO, "Riesgo": ACENTO_OSCURO, "Vegetación": VERDE}
FUENTE = "Inter, 'Segoe UI', system-ui, -apple-system, sans-serif"
PIE = "Fuente: IAEST e IDEAragon, Gobierno de Aragón (CC BY 4.0)"

pio.templates["incendios"] = go.layout.Template(layout=go.Layout(
    font=dict(family=FUENTE, size=14, color=TINTA),
    title=dict(font=dict(size=18, color=TINTA), x=0, xanchor="left", y=0.97),
    paper_bgcolor=FONDO, plot_bgcolor=FONDO,
    colorway=[ACENTO, ACENTO_OSCURO, NEUTRO, VERDE, ACENTO_CLARO],
    xaxis=dict(showgrid=False, linecolor=REJILLA, ticks="outside", tickcolor=REJILLA, title_font=dict(color=TINTA_2)),
    yaxis=dict(gridcolor=REJILLA, zeroline=False, linecolor=FONDO, title_font=dict(color=TINTA_2)),
    legend=dict(orientation="h", y=1.0, yanchor="bottom", x=0, title_text="", font=dict(color=TINTA_2)),
    margin=dict(l=10, r=10, t=72, b=78),
    hoverlabel=dict(bgcolor="white", font=dict(family=FUENTE, color=TINTA), bordercolor=REJILLA),
    separators=",.",  # formato español: 1.234,5
))
pio.templates.default = "plotly_white+incendios"


def pie_fuente(fig, texto=PIE):
    fig.add_annotation(text=texto, xref="paper", yref="paper", x=0, y=-0.3, showarrow=False,
                       xanchor="left", yanchor="top", font=dict(size=11, color=TINTA_2))
    return fig
