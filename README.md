# 🔥 ¿Dónde prevenir primero?

**Priorización de la prevención de incendios forestales en los 731 municipios de Aragón**, con datos abiertos oficiales del Gobierno de Aragón.

Proyecto del **Datatón Aragón Open Data** (EINA, Universidad de Zaragoza, 3 de diciembre de 2026), desarrollado en equipo en menos de tres horas.

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-gráficas-3F4F75?logo=plotly&logoColor=white)
![Datos](https://img.shields.io/badge/datos-CC%20BY%204.0-2b5d3f)
![Licencia](https://img.shields.io/badge/código-MIT-lightgrey)

![Mapa de prioridad y ficha de municipio](assets/captura_1_mapa.jpg)

> *English summary:* an interactive Streamlit app that ranks Aragon's 731 municipalities for wildfire prevention by combining 30 years of fire history, the official wildfire-risk classification and land-cover data. Every score is explainable, weights are adjustable, and a back-test on 2024–2025 (data the index never saw) shows the top 20 % of municipalities concentrated **63 % of the burned area**.

## El problema
En Aragón se registraron **10.502 incendios forestales y 83.429 ha quemadas entre 1995 y 2023**; solo en 2022 ardieron 21.532 ha. Los recursos de prevención son limitados, así que la pregunta no es *si* prevenir, sino **dónde empezar y con qué medida**.

## Qué dicen los datos
- **El 68 % de los siniestros tiene causa humana** (2001–2025): 51 % negligencias y accidentes y 16 % intencionados. El rayo explica el 22 %.
- **Hay estacionalidad:** junio–agosto suman el 43 % de los siniestros y febrero–marzo otro 24 %.
- **El problema está concentrado:** el 12 % de los municipios suma la mitad de los siniestros de 2014–2023.
- **Donde más ha ardido no coincide con donde el riesgo oficial es mayor** (correlación de Spearman entre ambos rankings: 0,04). Por eso el índice combina los dos y la app señala **66 «puntos ciegos»**: municipios con riesgo oficial bajo que arden mucho.

## Resultados
Comprobación temporal: el índice solo usa incendios hasta 2023. ¿Cuánto de lo que ardió en **2024–2025** cayó en el 20 % de municipios que marca como prioritarios? (al azar sería un 20 %)

| Ranking | % de incendios | % de hectáreas quemadas |
|---|---|---|
| **Índice combinado (por defecto)** | 32 % | **63 %** |
| Solo histórico | 54 % | 56 % |
| Solo riesgo oficial | 22 % | 46 % |
| Al azar | 20 % | 20 % |

Combinar factores capta mejor dónde se quema más superficie que cualquiera de ellos por separado. Es una primera comprobación: 2024 y 2025 son provisionales y fueron años con poca superficie quemada.

## Cómo funciona
```
Índice = 0,4·Histórico + 0,4·Riesgo + 0,2·Vegetación     (pesos ajustables en la app)
```
| Factor | Cálculo | Fuente |
|---|---|---|
| Histórico | 50 % siniestros + 50 % hectáreas de 2014–2023, en escala log (para que un único gran incendio no lo domine todo) | IAEST, tabla 141201A03 |
| Riesgo | Media en la superficie del municipio de la *Clasificación del Riesgo de Incendio Forestal* (tipo 1 = máximo) | IDEAragon `VISOR2D:zar_incendio` |
| Vegetación | % del término con bosque, matorral o pastizal (combustible forestal) | IDEAragon, CORINE Land Cover 2018 |

Cada factor se normaliza entre 0 y 1. Además, cruzando histórico y riesgo por la mediana, cada municipio cae en uno de **cuatro tipos** («arde y es de riesgo», «arde sin riesgo», «riesgo sin arder», «ni lo uno ni lo otro»), y cada tipo lleva asociada una **acción de prevención recomendada**.

### Detalles técnicos
- **Capas geográficas sin descargarlas:** la capa de riesgo tiene 1,18 millones de polígonos. En lugar de descargarla, se pide por **WMS** como imagen con un **estilo SLD propio** (un color exacto por clase) y se agrega por municipio rasterizando los límites con Pillow. Sin geopandas ni GDAL.
- **Lector PC-Axis propio** (`src/px.py`, sin dependencias) para las tablas `.px` del IAEST.
- **Validación de datos:** la suma de los siniestros municipales coincide con el total de Aragón en todos los años, y la suma de las causas con el total anual.
- **Funciona sin internet:** todo está precalculado en `data/processed/`; el GeoJSON municipal se simplifica a ~100 m para que el mapa cargue rápido.

## La app
| | |
|---|---|
| ![Cuatro tipos de municipio](assets/captura_4_cuatro_tipos.jpg) | ![Ranking](assets/captura_5_ranking.jpg) |
| **Cuatro tipos:** histórico frente a riesgo oficial; cada cuadrante pide una prevención distinta. | **Ranking** de prioridad que se recalcula al mover los pesos. |

- **Mapa** de Aragón coloreado por prioridad, tipo de municipio o puntos ciegos; se hace clic en un municipio para abrir su ficha.
- **Ficha** de cada municipio: puesto, desglose del índice, por qué está ahí, histórico 1995–2025 y qué hacer primero.
- **Criterios predefinidos** («Equilibrado», «Donde más ha ardido», «Riesgo oficial», «Combustible forestal») y pesos ajustables a mano.
- Filtro por **provincia o comarca**, lista de prioridades descargable en **CSV**, estadísticas de la zona y pestaña de **método y fiabilidad**.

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
Comprobar que todas las gráficas se generan para cada zona: `python src/probar.py`.

## Estructura
```
app.py                         App Streamlit
src/px.py                      Lector de ficheros PC-Axis (.px) sin dependencias
src/preparar_datos.py          Histórico, meses y causas → CSV
src/riesgo_vegetacion.py       Agregación municipal de capas WMS (riesgo y vegetación)
src/simplificar_geo.py         Simplificación del GeoJSON municipal
src/indice.py                  Índice, tipos de municipio y validación temporal
src/graficas.py, estilo.py     Gráficas Plotly y plantilla visual común
src/exportar.py                Exporta las gráficas a PNG/HTML (assets/)
src/probar.py                  Prueba de humo de las gráficas por zona
notebooks/                     Exploración, validación, índice y sensibilidad
data/raw/                      Descargas originales
data/processed/                CSV y GeoJSON listos para usar
```

## Datos y licencia
| Dato | Organismo | Acceso |
|---|---|---|
| Incendios forestales y superficie afectada por municipios, comarcas y provincias (1995–2025) | IAEST / Dpto. de Medio Ambiente y Turismo, Gobierno de Aragón | [opendata.aragon.es](https://opendata.aragon.es/datos/catalogo/dataset/incendios-forestales-y-superficie-forestal-afectada-por-municipios-comarcas-y-provincias-aragon) |
| Incendios por meses (141201A01) y causas (141201B01, 141201B02) | IAEST | `servicios3.aragon.es/iaeaxi` |
| Límites municipales, Clasificación del Riesgo de Incendio Forestal, CORINE Land Cover 2018 | IDEAragon (GeoServer) | `idearagon.aragon.es/geoserver` |

Datos de Aragón Open Data bajo licencia **CC BY 4.0**, descargados el 3/12/2026. Código bajo licencia [MIT](LICENSE).

## Limitaciones
- 2024 y 2025 son datos provisionales y no entran en el índice.
- El riesgo y la vegetación se calculan a 150 m/píxel: sirve para un indicador municipal, no para planificar parcelas.
- El índice **prioriza, no predice**. La acción recomendada es orientativa.

## Trabajo futuro
- Vista para ciudadanos: «¿tu pueblo está en riesgo?».
- Meteorología en tiempo real (índice de peligro diario) y actualización automática anual del histórico.
- Causas a nivel municipal, si llegan a publicarse.

## Equipo
Proyecto en equipo de estudiantes de 2.º de Ingeniería Informática (EINA, Universidad de Zaragoza).
