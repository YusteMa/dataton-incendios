"""Prueba cada función con Aragón entero, con cada provincia y con una comarca.

    .venv\\Scripts\\python src\\probar.py
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import graficas as g  # noqa: E402

D = Path(__file__).resolve().parents[1] / "data" / "processed"
ar = pd.read_csv(D / "historico_aragon.csv")
me = pd.read_csv(D / "meses_provincia.csv")
ca = pd.read_csv(D / "causas_aragon.csv")
ix = pd.read_csv(D / "indice_prioridad.csv")

zonas = {"Aragón": ix}
zonas.update({p: ix[ix.provincia == p] for p in ("Huesca", "Teruel", "Zaragoza")})
zonas["Comarca de Calatayud"] = ix[ix.comarca == "Comunidad de Calatayud"]
zonas["Comarca pequeña"] = ix[ix.comarca == ix.comarca.value_counts().idxmin()]

errores = 0


def prueba(nombre, fn, *a, **k):
    global errores
    try:
        f = fn(*a, **k)
        print(f"OK   {nombre:38s} | {f.layout.title.text[3:-4]}")
    except Exception as e:  # noqa: BLE001
        errores += 1
        print(f"FALLO {nombre:37s} | {type(e).__name__}: {e}")


prueba("G1 evolucion_anual", g.evolucion_anual, ar)
for t in ("Aragón", "Huesca", "Teruel", "Zaragoza"):
    prueba(f"G2 estacionalidad territorio={t}", g.estacionalidad, me, territorio=t)
    prueba(f"G2 estacionalidad solo {t}", g.estacionalidad, me[me.territorio == t])
    prueba(f"G3 causas territorio={t}", g.causas, ca, territorio=t)
    prueba(f"G3 causas solo {t}", g.causas, ca[ca.territorio == t])
for z, d in zonas.items():
    prueba(f"G4 concentracion {z}", g.concentracion, d)
    prueba(f"G5 top_municipios {z}", g.top_municipios, d)
    prueba(f"G6 historico_vs_riesgo {z}", g.historico_vs_riesgo, d)
    prueba(f"G7 top_prioridad {z}", g.top_prioridad, d)
prueba("G7 pesos hist=1 riesgo=0 veg=0", g.top_prioridad, ix, pesos={"hist": 1, "riesgo": 0, "veg": 0})
prueba("G7 pesos 0,2/0,2/0,6", g.top_prioridad, ix, pesos={"hist": 0.2, "riesgo": 0.2, "veg": 0.6})
print("\nErrores:", errores)
sys.exit(1 if errores else 0)
