# 🔥 ¿Dónde prevenir primero?

**Mapa de prioridad de prevención de incendios forestales para los 731 municipios de Aragón**, construido con datos abiertos oficiales del Gobierno de Aragón.
Proyecto del Datatón Aragón Open Data (EINA, Universidad de Zaragoza, 3 de diciembre de 2026).

<!-- ![Demo](assets/demo.gif) -->

## El problema
En Aragón se registraron **10.502 incendios forestales y 83.429 ha quemadas entre 1995 y 2023**. Solo en 2022 ardieron 21.532 ha. Los recursos de prevención son limitados, así que la pregunta no es *si* prevenir, sino **dónde empezar**.

## Qué dicen los datos
- **El 68 % de los siniestros tiene causa humana** (2001–2025): 51 % negligencias y accidentes y 16 % intencionados. El rayo explica el 22 %.
- **Hay estacionalidad:** junio–agosto suman el 43 % de los siniestros y febrero–marzo otro 24 %.
- **El problema está concentrado:** el 12 % de los municipios suma la mitad de los siniestros de 2014–2023.
- **Donde más ha ardido no coincide con donde el riesgo oficial es mayor:** la correlación de Spearman entre ambos rankings es de 0,04. Por eso el índice combina los dos.

## Cómo funciona
```
Índice = 0,4·Histórico + 0,4·Riesgo + 0,2·Vegetación     (pesos ajustables en la app)
```
| Factor | Cálculo | Fuente |
|---|---|---|
| Histórico | 50 % siniestros + 50 % hectáreas de 2014–2023, en escala log (para que un único gran incendio no lo domine todo) | IAEST, tabla 141201A03 |
| Riesgo | Media en la superficie del municipio de la *Clasificación del Riesgo de Incendio Forestal* (tipo 1 = máximo) | IDEAragon `VISOR2D:zar_incendio` |
| Vegetación | % del término con bosque, matorral o pastizal (combustible forestal) | IDEAragon, CORINE Land Cover 2018 |

Cada factor se normaliza entre 0 y 1. La app muestra el **desglose** del índice de cada municipio y una **acción de prevención recomendada** según el factor que más pesa.

**Detalle técnico:** las capas de riesgo (1,18 millones de polígonos) y vegetación no se descargan. Se piden por **WMS** como imagen con un estilo SLD propio (un color exacto por clase) y se agregan por municipio rasterizando los límites con Pillow. Así no hace falta geopandas.

**Validación:** la suma de los siniestros municipales coincide con el total de Aragón en todos los años, y la suma de las causas con el total anual.

## La app
- Mapa coroplético de Aragón por índice de prioridad y buscador de municipios.
- Ficha de cada municipio: ranking, desglose del índice, riesgo oficial, % forestal, histórico 1995–2025 y acción recomendada.
- Sliders de pesos que recalculan el mapa y el ranking en vivo.
- Pestañas de histórico (por año, mes y causa), ranking por municipio o comarca (descargable en CSV) y metodología.
- Funciona **sin internet**: todo está precalculado en `data/processed/`.

## Ejecutar en local
```bash
python -m venv .venv
.venv\Scripts\activate           # Windows  (source .venv/bin/activate en Linux/macOS)
pip install -r requirements.txt
streamlit run app.py
```
Para regenerar los datos desde las fuentes (necesita internet):
```bash
python src/preparar_datos.py        # .px del IAEST → CSV
python src/riesgo_vegetacion.py     # WMS de IDEAragon → riesgo y vegetación por municipio
python src/simplificar_geo.py       # GeoJSON municipal ligero para el mapa
python src/indice.py                # indice_prioridad.csv
```

## Estructura
```
app.py                         App Streamlit
src/px.py                      Lector de ficheros PC-Axis (.px) sin dependencias
src/preparar_datos.py          Histórico, meses y causas → CSV
src/riesgo_vegetacion.py       Agregación municipal de capas WMS
src/indice.py                  Cálculo del índice (compartido por la app y el notebook)
notebooks/01_exploracion_e_indice.ipynb   Exploración, validación, índice y sensibilidad
data/raw/                      Descargas originales
data/processed/                CSV y GeoJSON listos para usar
```

## Datos y licencia
| Dato | Organismo | Acceso |
|---|---|---|
| Incendios forestales y superficie afectada por municipios, comarcas y provincias (1995–2025) | IAEST / Dpto. de Medio Ambiente y Turismo, Gobierno de Aragón | [opendata.aragon.es](https://opendata.aragon.es/datos/catalogo/dataset/incendios-forestales-y-superficie-forestal-afectada-por-municipios-comarcas-y-provincias-aragon) |
| Incendios por meses (141201A01) y causas (141201B01, 141201B02) | IAEST | `servicios3.aragon.es/iaeaxi` |
| Límites municipales, Clasificación del Riesgo de Incendio Forestal, CORINE Land Cover 2018 | IDEAragon (GeoServer) | `idearagon.aragon.es/geoserver` |

Datos de Aragón Open Data bajo licencia **CC BY 4.0**. Datos descargados el 3/12/2026. Código bajo licencia MIT.

## Limitaciones
- 2024 y 2025 son datos provisionales y no entran en el índice.
- El riesgo y la vegetación se calculan a 150 m/píxel: sirve para un indicador municipal, no para la planificación de parcelas.
- El índice **prioriza, no predice**. La acción recomendada es orientativa.

## Trabajo futuro
- Vista para ciudadanos: «¿tu pueblo está en riesgo?».
- Incorporar meteorología en tiempo real (índice de peligro diario) y actualizar el histórico cada año de forma automática.
- Causas a nivel municipal, si llegan a publicarse.

## Equipo
Equipo de 2.º de Ingeniería Informática (EINA, UNIZAR).
