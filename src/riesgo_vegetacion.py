"""Agrega por municipio dos capas del GeoServer de IDEAragon sin geopandas.

Método: se pide cada capa por WMS como PNG con un estilo SLD propio
(un color exacto por clase, sin antialias) sobre el bbox de Aragón en
EPSG:25830, y se cuentan los píxeles de cada clase dentro de la máscara
de cada municipio (polígonos rasterizados con Pillow).
Resolución ~150 m/píxel: suficiente para un indicador municipal.

Salidas:
  data/processed/riesgo_municipio.csv     cod_ine, pct_riesgo_alto, pct_riesgo_medio, riesgo_medio (0-1)
  data/processed/vegetacion_municipio.csv cod_ine, pct_bosque, pct_matorral, pct_forestal

Uso:  .venv/Scripts/python src/riesgo_vegetacion.py
"""
import io
import json
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parents[1]
RAW, OUT = RAIZ / "data" / "raw", RAIZ / "data" / "processed"
WMS = "https://idearagon.aragon.es/geoserver/wms"
RES = 150  # metros por píxel


def regla(filtro, color):
    return (f"<Rule><ogc:Filter>{filtro}</ogc:Filter><PolygonSymbolizer><Fill>"
            f'<CssParameter name="fill">{color}</CssParameter></Fill></PolygonSymbolizer></Rule>')


def igual(prop, valor):
    return (f"<ogc:PropertyIsEqualTo><ogc:PropertyName>{prop}</ogc:PropertyName>"
            f"<ogc:Literal>{valor}</ogc:Literal></ogc:PropertyIsEqualTo>")


def como(prop, patron):
    return (f'<ogc:PropertyIsLike wildCard="*" singleChar="." escape="!"><ogc:PropertyName>{prop}'
            f"</ogc:PropertyName><ogc:Literal>{patron}</ogc:Literal></ogc:PropertyIsLike>")


def pedir_png(capa, reglas, bbox, w, h, cache):
    if cache.exists():
        return np.array(Image.open(cache).convert("RGBA"))
    sld = ('<StyledLayerDescriptor version="1.0.0" xmlns="http://www.opengis.net/sld" '
           'xmlns:ogc="http://www.opengis.net/ogc"><NamedLayer>'
           f"<Name>{capa}</Name><UserStyle><FeatureTypeStyle>{''.join(reglas)}"
           "</FeatureTypeStyle></UserStyle></NamedLayer></StyledLayerDescriptor>")
    p = dict(SERVICE="WMS", VERSION="1.1.1", REQUEST="GetMap", LAYERS=capa, STYLES="",
             SRS="EPSG:25830", BBOX=",".join(map(str, bbox)), WIDTH=w, HEIGHT=h,
             FORMAT="image/png", TRANSPARENT="TRUE", SLD_BODY=sld, format_options="antialias:none")
    req = urllib.request.Request(WMS, data=urllib.parse.urlencode(p).encode())
    datos = urllib.request.urlopen(req, timeout=300).read()
    if datos[:4] != b"\x89PNG":
        raise RuntimeError(datos[:500])
    cache.write_bytes(datos)
    return np.array(Image.open(io.BytesIO(datos)).convert("RGBA"))


def anillos(geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    for poly in polys:
        yield poly[0], poly[1:]  # exterior, huecos


def main():
    gj = json.loads((RAW / "municipios_25830.geojson").read_text(encoding="utf-8"))
    xs, ys = [], []
    for f in gj["features"]:
        for ext, _ in anillos(f["geometry"]):
            xs += [p[0] for p in ext]
            ys += [p[1] for p in ext]
    minx, miny, maxx, maxy = min(xs) - 500, min(ys) - 500, max(xs) + 500, max(ys) + 500
    w, h = int((maxx - minx) / RES), int((maxy - miny) / RES)
    bbox = (minx, miny, maxx, maxy)
    print(f"Imagen {w}x{h} px a {RES} m/px")

    # Riesgo: R = 30*tipo  (tipo 1 = máximo riesgo ... 7 = mínimo)
    riesgo = pedir_png("VISOR2D:zar_incendio",
                       [regla(igual("tipo", t), f"#{t * 30:02x}0000") for t in range(1, 8)],
                       bbox, w, h, RAW / "wms_zar_incendio.png")
    # Vegetación CORINE 2018: G=200 bosque (31x), G=100 matorral/pastizal (32x); el resto queda transparente
    veg = pedir_png("VISOR2D:CLC2018_N3",
                    [regla(como("code_18", "31*"), "#00c800"), regla(como("code_18", "32*"), "#006400")],
                    bbox, w, h, RAW / "wms_clc2018.png")
    tipo_px = np.where(riesgo[..., 3] > 0, np.rint(riesgo[..., 0] / 30), 0).astype(int)
    veg_px = np.where(veg[..., 3] > 0, veg[..., 1], 0)

    def a_px(p):
        return ((p[0] - minx) / RES, (maxy - p[1]) / RES)

    filas_r, filas_v = [], []
    for f in gj["features"]:
        img = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(img)
        for ext, huecos in anillos(f["geometry"]):
            d.polygon([a_px(p) for p in ext], fill=1)
            for hu in huecos:
                d.polygon([a_px(p) for p in hu], fill=0)
        m = np.array(img, dtype=bool)
        cod = str(f["properties"]["c_muni_ine"]).zfill(5)
        t = tipo_px[m]
        t = t[(t >= 1) & (t <= 7)]
        n = max(len(t), 1)
        filas_r.append(dict(
            cod_ine=cod,
            pct_riesgo_alto=round(100 * np.isin(t, [1, 2, 3]).sum() / n, 2),
            pct_riesgo_medio=round(100 * np.isin(t, [4, 5, 6]).sum() / n, 2),
            riesgo_medio=round(float(((7 - t) / 6).mean()) if len(t) else np.nan, 4),
            px_riesgo=len(t)))
        v = veg_px[m]
        nv = max(int(m.sum()), 1)  # denominador: superficie total del municipio
        filas_v.append(dict(
            cod_ine=cod,
            pct_bosque=round(100 * (v == 200).sum() / nv, 2),
            pct_matorral=round(100 * (v == 100).sum() / nv, 2),
            pct_forestal=round(100 * np.isin(v, [100, 200]).sum() / nv, 2),
            px_veg=int(m.sum())))

    OUT.mkdir(parents=True, exist_ok=True)
    r, v = pd.DataFrame(filas_r), pd.DataFrame(filas_v)
    r.to_csv(OUT / "riesgo_municipio.csv", index=False)
    v.to_csv(OUT / "vegetacion_municipio.csv", index=False)
    print(r.describe().round(2), v.describe().round(2), sep="\n")


if __name__ == "__main__":
    main()
