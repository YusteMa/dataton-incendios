import nbformat as nbf
nb = nbf.v4.new_notebook()
C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s))
code = lambda s: C.append(nbf.v4.new_code_cell(s))

md("""# ¿Dónde prevenir primero? — Exploración, transformación e índice
**Datatón Aragón Open Data · Incendios forestales (EINA-UNIZAR, 3/12/2026)**

Objetivo: priorizar la **prevención de incendios forestales** en los 731 municipios de Aragón combinando tres fuentes oficiales:

| Factor | Fuente | Dataset / capa |
|---|---|---|
| Histórico | IAEST (Gobierno de Aragón) | Tabla 141201A03: incendios y superficie afectada por municipio, 1995–2025 |
| Meses y causas | IAEST | Tablas 141201A01 (meses) y 141201B01/B02 (causas) |
| Geometría | IDEAragon GeoServer | `VISOR2D:Municipio` |
| Riesgo | IDEAragon GeoServer | `VISOR2D:zar_incendio`: Clasificación del Riesgo de Incendio Forestal (tipos 1–7) |
| Vegetación | IDEAragon GeoServer | `VISOR2D:CLC2018_N3`: CORINE Land Cover 2018 |

Licencia de los datos: CC BY 4.0 (Aragón Open Data). Los scripts de `src/` regeneran todos los ficheros de `data/processed/`.""")
code("""import sys, json
from pathlib import Path
import pandas as pd, numpy as np
import plotly.express as px
RAIZ = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()
sys.path.insert(0, str(RAIZ / 'src'))
from px import leer_px
from indice import cargar_componentes, calcular_indice, PESOS_DEFECTO, ANIOS
RAW, PROC = RAIZ / 'data/raw', RAIZ / 'data/processed'
pd.set_option('display.width', 160)""")

md("""## 1. Lectura de los datos del IAEST (formato PC-Axis)
El visor del IAEST limita las consultas a 5.000 celdas, así que descargamos el `.px` completo desde `servicios3.aragon.es/iaeaxi_docs/14/12/01/141201A03.px` y lo leemos con un lector propio (`src/px.py`, sin dependencias).
El territorio trae el **código INE** («22001 Abiego»), lo que permite unirlo a la geometría sin ambigüedad.""")
code("""filas, meta = leer_px(RAW / '141201A03.px')
bruto = pd.DataFrame(filas)
print(len(bruto), 'celdas ·', bruto['valor'].isna().mean().round(3), 'sin dato ("..")')
bruto.head()""")
code("""hist = pd.read_csv(PROC / 'historico_municipio.csv', dtype={'cod_ine': str})
ar = pd.read_csv(PROC / 'historico_aragon.csv')
print(hist['cod_ine'].nunique(), 'municipios ·', hist['anio'].min(), '–', hist['anio'].max())
hist.head()""")

md("## 2. Validación: ¿cuadran los datos?")
code("""suma = hist.groupby('anio')['siniestros'].sum()
comp = ar.set_index('anio')[['siniestros']].rename(columns={'siniestros': 'total_aragon'}).assign(suma_municipios=suma)
comp['diferencia'] = comp['total_aragon'] - comp['suma_municipios']
print('Años con diferencia distinta de 0:', int((comp['diferencia'].abs() > 0).sum()))
comp.tail(8)""")

md("## 3. Qué dicen los datos")
code("""fig = px.bar(ar, x='anio', y='siniestros', color='provisional', title='Siniestros por año en Aragón (2024–25 provisionales)',
             color_discrete_map={False: '#e6550d', True: '#fdae6b'})
fig.show()
cerr = ar[~ar['provisional']]
print(f"1995–2023: {cerr['siniestros'].sum():,.0f} siniestros y {cerr['ha_total'].sum():,.0f} ha")
print('Peor año en hectáreas:', int(cerr.loc[cerr['ha_total'].idxmax(), 'anio']), f"({cerr['ha_total'].max():,.0f} ha)")""")
code("""meses = pd.read_csv(PROC / 'meses_provincia.csv')
mm = meses[(meses.territorio == 'Aragón') & (meses.indicador.str.strip() == 'Número de siniestros')]
mm = mm.groupby(['n_mes', 'mes'], as_index=False)['valor'].sum().sort_values('n_mes')
mm['pct'] = (100 * mm['valor'] / mm['valor'].sum()).round(1)
px.bar(mm, x='mes', y='valor', text='pct', title=f'Siniestros por mes ({meses.anio.min()}–{meses.anio.max()}), % del total').show()""")
code("""causas = pd.read_csv(PROC / 'causas_aragon.csv')
ca = causas[causas.territorio == 'Aragón']
g = ca.groupby('grupo')['siniestros'].sum().sort_values(ascending=False)
(100 * g / g.sum()).round(1).to_frame('% siniestros 2001–2025')""")
code("""ventana = hist[hist['anio'].between(*ANIOS)].groupby('municipio')['siniestros'].sum().sort_values(ascending=False)
acum = ventana.cumsum() / ventana.sum()
for p in (0.5, 0.8):
    n = int((acum < p).sum()) + 1
    print(f'El {100*n/len(ventana):.1f} % de los municipios ({n}) concentra el {int(p*100)} % de los siniestros {ANIOS[0]}–{ANIOS[1]}')""")

md("""## 4. Riesgo y vegetación por municipio (sin geopandas)
Las capas de IDEAragon son polígonos muy detallados (la de riesgo tiene 1,18 millones). En lugar de descargarlas, pedimos al **WMS** una imagen de Aragón a 150 m/píxel con un **estilo SLD propio** (un color exacto por clase y sin antialias) y contamos los píxeles de cada clase dentro de cada municipio, rasterizado con Pillow (`src/riesgo_vegetacion.py`).
- **Riesgo:** tipos 1–3 = alto, 4–6 = medio, 7 = bajo. `riesgo_medio` = media de (7 − tipo)/6 en la superficie municipal.
- **Vegetación:** % de bosque (CLC 31x) + matorral y pastizal (CLC 32x) = combustible forestal.""")
code("""r = pd.read_csv(PROC / 'riesgo_municipio.csv', dtype={'cod_ine': str})
v = pd.read_csv(PROC / 'vegetacion_municipio.csv', dtype={'cod_ine': str})
r.describe().round(2).T.join(v.describe().round(2).T, how='outer', rsuffix='_v')[['mean', '50%', 'max']]""")

md(f"""## 5. Índice de prioridad
`indice = w_h·hist_n + w_r·riesgo_n + w_v·veg_n` (pesos por defecto 0,4 · 0,4 · 0,2), cada factor normalizado min–max sobre los 731 municipios.
- `hist_n` = 0,5·minmax(log(1+siniestros)) + 0,5·minmax(log(1+ha)) en 2014–2023 (los 10 últimos años cerrados). El log evita que un único gran incendio lo domine todo.
- La **acción recomendada** depende del factor que más aporta.""")
code("""comp = cargar_componentes()
res = calcular_indice(comp)
res[['ranking', 'municipio', 'comarca', 'indice', 'hist_n', 'riesgo_n', 'veg_n', 'dominante']].head(15).round(3)""")
code("""print(res['nivel'].value_counts())
res.groupby('comarca')['indice'].mean().sort_values(ascending=False).head(10).round(3)""")

md("""## 5b. Cuatro tipos de municipio y puntos ciegos
Cruzando histórico y riesgo oficial (corte por la mediana de Aragón) salen cuatro tipos, y la acción recomendada depende del tipo.
**Puntos ciegos** (definición estricta): municipios en el 20 % más alto del histórico y en el 40 % más bajo del riesgo oficial.""")
code("""print(res['tipo_nombre'].value_counts())
h10 = hist[hist['anio'].between(*ANIOS)].groupby('cod_ine')['siniestros'].sum()
h25 = hist[hist['anio'].isin([2024, 2025])].groupby('cod_ine')['siniestros'].sum()
ciegos = res[res['punto_ciego']]
print(f"{len(ciegos)} puntos ciegos: {100*h10[h10.index.isin(ciegos.cod_ine)].sum()/h10.sum():.1f} % de los incendios {ANIOS[0]}-{ANIOS[1]} "
      f"y {100*h25[h25.index.isin(ciegos.cod_ine)].sum()/h25.sum():.1f} % de los de 2024-2025")
ciegos.sort_values('hist_n', ascending=False)[['municipio', 'comarca', 'siniestros_10a', 'pct_riesgo_alto']].head(10)""")

md("## 6. Sensibilidad: ¿cambia mucho el ranking si cambian los pesos?")
code("""escenarios = {'Por defecto (0,4/0,4/0,2)': PESOS_DEFECTO,
              'Solo histórico': {'hist': 1, 'riesgo': 0, 'veg': 0},
              'Solo riesgo': {'hist': 0, 'riesgo': 1, 'veg': 0},
              'Iguales': {'hist': 1, 'riesgo': 1, 'veg': 1}}
top = {k: set(calcular_indice(comp, w).head(50)['cod_ine']) for k, w in escenarios.items()}
base = top['Por defecto (0,4/0,4/0,2)']
pd.DataFrame({k: [len(base & s)] for k, s in top.items()}, index=['coincidencias con el top 50 por defecto'])""")
code("""from scipy.stats import spearmanr  # noqa
""" if False else """rk = {k: calcular_indice(comp, w).set_index('cod_ine')['ranking'] for k, w in escenarios.items()}
pd.DataFrame(rk).corr(method='spearman').round(2)""")

md("## 7. Exportación")
code("""cols = ['cod_ine', 'municipio', 'comarca', 'provincia', 'siniestros_10a', 'ha_10a', 'pct_riesgo_alto', 'pct_forestal',
        'hist_n', 'riesgo_n', 'veg_n', 'indice', 'ranking', 'nivel', 'dominante', 'tipo_nombre', 'punto_ciego', 'accion']
res[cols].to_csv(PROC / 'indice_prioridad.csv', index=False)
print('Guardado', PROC / 'indice_prioridad.csv')""")
md("""## Conclusiones y limitaciones
- Los datos son coherentes: la suma de los municipios coincide con el total de Aragón y la de las causas con el total anual.
- **El 68 % de los siniestros (2001–2025) tiene causa humana** (51 % negligencias y accidentes, 16 % intencionados), frente al 22 % por rayo: hay margen para la prevención.
- **Estacionalidad:** junio–agosto suman el 43 % de los siniestros y febrero–marzo otro 24 %.
- **Concentración:** el 12 % de los municipios suma la mitad de los siniestros de 2014–2023.
- **Dónde ha ardido no es dónde el riesgo oficial es mayor:** la correlación entre el ranking «solo histórico» y el ranking «solo riesgo» es de 0,04. Por eso el índice combina ambos factores.
- El índice **prioriza, no predice**. Los pesos son una decisión técnica y por eso son ajustables en la app.
- Limitaciones: 2024–2025 son provisionales; riesgo y vegetación están calculados a 150 m/píxel; la acción recomendada es orientativa.""")
nb["cells"] = C
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "notebooks/01_exploracion_e_indice.ipynb")
print("ok")
