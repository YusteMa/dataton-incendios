"""Reduce el GeoJSON municipal para el mapa web: coordenadas redondeadas a 3 decimales
(~100 m) y sin puntos consecutivos repetidos. Las fronteras compartidas siguen encajando."""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def anillo(r):
    out = []
    for x, y in r:
        p = [round(x, 3), round(y, 3)]
        if not out or out[-1] != p:
            out.append(p)
    if out[0] != out[-1]:
        out.append(out[0])
    return out if len(out) >= 4 else None


gj = json.loads((RAIZ / "data/raw/municipios_4326.geojson").read_text(encoding="utf-8"))
feats = []
for f in gj["features"]:
    g = f["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    nuevos = []
    for poly in polys:
        rs = [anillo(r) for r in poly]
        if rs[0]:
            nuevos.append([r for r in rs if r])
    p = f["properties"]
    feats.append({"type": "Feature", "id": str(p["c_muni_ine"]).zfill(5),
                  "properties": {"cod_ine": str(p["c_muni_ine"]).zfill(5), "municipio": p["d_muni_ine"]},
                  "geometry": {"type": "MultiPolygon", "coordinates": nuevos}})
out = RAIZ / "data/processed/municipios_aragon.geojson"
out.write_text(json.dumps({"type": "FeatureCollection", "features": feats}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(len(feats), "municipios,", round(out.stat().st_size / 1e6, 2), "MB")
