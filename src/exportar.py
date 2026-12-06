"""Exporta las gráficas de src/graficas.py a assets/ (PNG para presentaciones y HTML interactivo).

    python src/exportar.py

Genera assets/G1...G7.png (1920x1080) y assets/G1...G7.html (plotly por CDN).
El PNG se dibuja a 1280x720 con scale=1.5 (= 1920x1080 px) para que el texto se lea en una slide.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import graficas  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
ASSETS = ROOT / "assets"


def leer():
    return {n: pd.read_csv(DATA / f"{n}.csv") for n in
            ("historico_aragon", "meses_provincia", "causas_aragon", "indice_prioridad")}


def main():
    ASSETS.mkdir(exist_ok=True)
    datos = leer()
    for nombre, (csv, fn) in graficas.FUNCIONES.items():
        fig = fn(datos[csv])
        fig.write_html(ASSETS / f"{nombre}.html", include_plotlyjs="cdn", config=graficas.CONFIG)
        png = graficas.ajustar_alto(fig, 720)
        png.layout.updatemenus = ()  # el desplegable no sirve en una imagen
        png.write_image(ASSETS / f"{nombre}.png", width=1280, height=720, scale=1.5)
        print("OK", nombre)


if __name__ == "__main__":
    main()
