# PLAN.md — Datatón Aragón Open Data: «¿Dónde prevenir primero?»

## ⚠️ Cambio a las 16:40: somos 3 (este reparto sustituye al de la sección 2)
| Persona | Qué hace | Entrega |
|---|---|---|
| **Mario + Claude Code** (portátil con el repo) | Datos ya descargados y validados, riesgo y vegetación por municipio, índice, app Streamlit, notebook y README | App funcionando a las 17:45 y capturas y vídeo a las 18:00 |
| **Persona 2 (Claude Code en su portátil)** | Gráficas G1–G7 en PNG y comprobación de las cifras, con `equipo/1_PROMPT_CLAUDE_CODE_graficas.md` y 5 CSV de `data/processed/` | Imprescindibles a las 17:15, resto a las 17:45 y script a las 18:00 |
| **Presentación** | Slides, fuentes, control del tiempo, introducción y cierre: `equipo/2_TAREAS_presentacion.md` | Slides completas a las 18:15 |

Datos ya resueltos en la exploración: el histórico por municipio, los meses y las causas (IAEST, en `.px` dentro de `data/raw`), la geometría (`VISOR2D:Municipio`), el riesgo (`VISOR2D:zar_incendio`) y la vegetación (`VISOR2D:CLC2018_N3`), todo del GeoServer de IDEAragon. **Hay gráficas por mes y por causa.**

## Contexto
Reto de incendios forestales (Aragón Open Data, EINA). Somos 4, tenemos de 16:25 a 18:15 para programar y de 18:15 a 19:00 para cerrar la presentación y ensayar. Hay que presentar en 5 minutos.
Idea: un **mapa de prioridad de prevención por municipio** con un índice explicable y pesos ajustables, más 2-3 gráficas del histórico.
Se valora: idea, adecuación al tema, solución, uso de datos e innovación. Por eso priorizamos:
**datos oficiales cruzados y citados**, un **índice que se pueda explicar** y una **demo que no falle**.

### Lo que ya sabemos del dataset principal (comprobado)
- «Incendios forestales y superficie forestal afectada, por municipios, comarcas y provincias. Aragón». Lo publica el IAEST con licencia CC BY 4.0.
  - Ficha: https://opendata.aragon.es/datos/catalogo/dataset/incendios-forestales-y-superficie-forestal-afectada-por-municipios-comarcas-y-provincias-aragon
  - Tabla: https://servicios3.aragon.es/iaeaxi/tabla.do?path=/14/12/01/&file=141201A03.px&type=pcaxis&L=0 (formato **PC-Axis .px**)
- Dimensiones: Año (1995–2025; 2024 y 2025 son provisionales), Territorio (Aragón, 3 provincias, 33 comarcas y unos 730 municipios) e Indicador.
- Indicadores: nº de siniestros, ha afectadas en total, ha de superficie arbolada y ha de no arbolada. «..» significa que no hay dato.
- **No trae mes ni causa.** Las gráficas por mes y por causa dependen de encontrar otra fuente (ver la exploración y el plan B).

### Decisiones tomadas (recomendación mía)
- **Trabajamos por municipio**, porque los datos lo permiten. La vista por comarca es opcional (se agrega con un `groupby`).
- **Sin geopandas.** Usamos pandas, un GeoJSON ya simplificado y `plotly` (`choropleth_map`) dentro de Streamlit. Folium queda fuera: el clic dentro de Streamlit da problemas y no aporta nada a la nota.
- **La zona se elige con un desplegable con buscador** (`st.selectbox`), que es lo seguro. El clic sobre el mapa solo se intenta si sobra tiempo.
- **La app no depende de internet.** Todo se precalcula en `data/processed/`. La capa WMS como fondo es opcional.
- **P2 y P3 trabajan en Google Colab**, así no instalan nada. Pasan sus ficheros por una carpeta compartida de Drive llamada `dataton/entregas/`.
- Repo: `C:\Users\Mario\dev\dataton-incendios`, con git.

---

## 1. Exploración de datos (16:25–16:45, 20 min como máximo)
Lo hacen los 4 a la vez. A las 16:45 se decide con lo que haya.

| Quién | Fuente | Qué revisar | Cómo descargar |
|---|---|---|---|
| P3 | Histórico IAEST (arriba) | ¿El territorio trae código INE («22001 Abiego») o solo el nombre? ¿Cuántos «..» hay? ¿Qué años tienen datos fiables? | En el visor `tabla.do`, exportar a CSV/XLSX. Si no deja: descargar el `.px` y leerlo con `pyaxis`. Si tampoco: abrir el `.px` como texto (ver plan B). |
| P1 | Límites municipales (geometría) | Que tenga los ~731 municipios **con código INE** | Primero IDEAragon/GeoServer con WFS `GetFeature&outputFormat=application/json`. Plan B: GeoJSON público de municipios de España filtrado por provincias 22, 44 y 50. Después, **simplificarlo en mapshaper.org** para que pese menos de 3 MB. |
| P2 | Riesgo | Buscar en opendata.aragon.es e IDEAragon «riesgo incendio forestal» y «zonas de alto riesgo». Probablemente sea la clasificación del territorio en tipos según la Orden de zonas de riesgo (hay que comprobarlo). ¿Viene por municipio o en polígonos? | Si es un CSV o un anexo por municipio, se descarga. Si son polígonos por WFS, se calcula el tipo dominante o el % de superficie en alto riesgo de cada municipio. |
| P4 | Vegetación y causas/meses | Vegetación: buscar la superficie forestal o arbolada por municipio (IAEST o Mapa Forestal). Causas/mes: buscar «incendios causas» en opendata o en la estadística EGIF del MITECO. | CSV si lo hay. El mapa de vegetación por WMS solo vale como capa visual. |

**Regla para elegir el nivel (16:45):** si el histórico y la geometría se pueden unir por código INE (o por nombre normalizado en ≥95 % de los casos), trabajamos por **municipio**. Si no, por **comarca**: son 33 nombres y se arreglan a mano en 10 minutos.
**Regla para el riesgo y la vegetación:** si a las 16:45 no hay un dato por municipio, se usa el plan B de la sección 5. No se sigue buscando.

---

## 2. Reparto de tareas y entregas

**Contratos de datos (se fijan a las 16:45 para que todos trabajen en paralelo):**
- `historico_municipio.csv`: `cod_ine`(str, 5 dígitos), `municipio`, `comarca`, `anio`, `siniestros`, `ha_total`, `ha_arbolada`, `ha_no_arbolada`
- `riesgo_municipio.csv`: `cod_ine`, `riesgo_raw` · `vegetacion_municipio.csv`: `cod_ine`, `veg_raw` (p. ej. el % forestal)
- `indice_prioridad.csv`: `cod_ine`, `municipio`, `comarca`, `hist_n`, `riesgo_n`, `veg_n`, `indice`, `ranking`, `componente_dominante`, `accion`
- `municipios_aragon.geojson`: con `properties.cod_ine`

| Hora | P1 · App (portátil con el repo) | P2 · Gráficas | P3 · Índice y notebook | P4 · Presentación |
|---|---|---|---|---|
| 16:45–17:05 | Repo, venv, `pip install`, `app.py` con el mapa pintado a partir de un **índice falso** | Saca el riesgo a `riesgo_municipio.csv` y lo pasa a P3 | Limpia el histórico y genera `historico_municipio.csv` | Saca la vegetación a CSV y lo pasa a P3. Monta el esqueleto de las slides |
| **17:05** | ← recibe `historico_municipio.csv` | ← recibe `historico_municipio.csv` | **entrega el histórico** a P1 y P2 | |
| 17:05–17:30 | Panel de la zona: histórico del municipio, riesgo y acción | Gráficas: evolución anual (siniestros y ha), top 15 municipios, concentración (curva tipo Pareto) | `src/indice.py`: normalización e índice. Notebook con todo explicado | Slides de problema y datos con cifras clave (las pide a P3) |
| **17:30 CHECKPOINT** | ← recibe `indice_prioridad.csv` y `indice.py`. **Integra** | **entrega 1ª versión de las gráficas** (PNG y funciones) a P1 y P4 | **entrega el índice** | Coge las gráficas |
| 17:30–18:00 | Sliders de pesos (recalcula en vivo), pestaña de gráficas y ranking top 10 | Gráficas por mes y causa **solo si P4 encontró los datos**. Si no, ha por siniestro y arbolada frente a no arbolada | Validar el índice con sentido común (¿los primeros son conocidos?). Notebook «Restart & Run All» | Slides de solución y crecimiento |
| **18:00 CONGELAR** | No se añade nada más: solo se arreglan fallos | Pasa las gráficas definitivas a P4 | Copia el notebook final a `notebooks/` del repo | Pide capturas a P1 |
| 18:00–18:15 | Capturas y **vídeo de la demo** (Xbox Game Bar, Win+Alt+R). README | Revisa las cifras de las slides | Escribe en el README la sección del índice y las fuentes | Lleva el tiempo de todos (regla de los 15 min) |

**P4 controla el tiempo:** a los 15 minutos de un bloqueo dice en voz alta «plan B».

---

## 3. Estructura del repo
```
dataton-incendios/
├── README.md
├── PLAN.md
├── requirements.txt          # pandas, plotly, streamlit, jupyter, pyaxis (opcional)
├── .gitignore                # .venv/, __pycache__/, .ipynb_checkpoints/
├── app.py                    # Streamlit: mapa, panel de zona, sliders, pestaña de gráficas
├── src/
│   ├── indice.py             # normalizar(), calcular_indice(pesos), accion_recomendada()
│   └── graficas.py           # funciones plotly de P2 (las usan la app y el notebook)
├── notebooks/
│   └── 01_exploracion_e_indice.ipynb   # entregable: carga → limpieza → índice → validación
├── data/
│   ├── raw/                  # descargas originales sin tocar + FUENTES.md (URL, fecha, licencia)
│   └── processed/            # los CSV y el GeoJSON de los contratos
└── assets/                   # PNG de gráficas, capturas, demo.mp4/gif
```

---

## 4. Producto mínimo (a las 18:15 sí o sí) y opcional

**Mínimo:**
1. `streamlit run app.py` arranca **sin internet** y muestra el mapa de Aragón coloreado por el índice.
2. Al elegir un municipio en el desplegable se ven: la serie de siniestros y ha de ese municipio, su nivel de riesgo, el desglose del índice (las 3 componentes) y la acción recomendada.
3. Sliders con los 3 pesos que recalculan el mapa y el top 10. Esto **es nuestra innovación**: el índice es transparente y se puede ajustar a lo que decida el técnico.
4. 3 gráficas del histórico (como PNG en las slides y como pestaña en la app).
5. Un notebook que se ejecuta de principio a fin, con fuentes y licencias.
6. Un vídeo de la demo de 60 a 90 segundos como respaldo.

**Opcional, por orden de prioridad:** clic sobre el mapa · vista por comarca · gráficas por mes y causa · capa WMS de vegetación o riesgo de fondo · exportar el ranking a CSV desde la app.
**Fuera de alcance (solo se menciona):** la vista para ciudadanos «¿tu pueblo está en riesgo?» y los datos meteorológicos en tiempo real.

### El índice (detalle para P3)
- `hist_n`: con los últimos 10 años cerrados (2014–2023; los provisionales van aparte), `0.5·minmax(log1p(siniestros)) + 0.5·minmax(log1p(ha_total))`. Se usa el **log** porque unos pocos incendios grandes deformarían el resto.
- `riesgo_n`: el tipo de riesgo pasado a una escala de 0 a 1 (o el % de superficie en alto riesgo).
- `veg_n`: `minmax(% superficie forestal)`.
- `indice = (w_h·hist_n + w_r·riesgo_n + w_v·veg_n) / (w_h+w_r+w_v)`. Por defecto los pesos son 0.4, 0.4 y 0.2.
- **Acción recomendada** según la componente que más pesa:
  - Histórico: vigilancia en la época de peligro, control de quemas agrícolas y campañas de concienciación.
  - Riesgo: franjas perimetrales en torno a los núcleos y un plan local de autoprotección.
  - Vegetación: gestión del combustible (desbroces, pastoreo controlado, clareos).
  - Un texto corto y genérico para cada caso. Se presenta como orientación, no como prescripción técnica.

---

## 5. Planes B (ningún bloqueo dura más de 15 min)

| Riesgo | Plan B |
|---|---|
| El visor del IAEST no exporta CSV | `pyaxis.parse(url)`. Si falla, abrir el `.px` en texto: `DATA=` es un vector en el orden de `VALUES`. Si tampoco, copiar y pegar la tabla filtrada por comarcas desde el visor. |
| El WFS o GeoServer no responde | GeoJSON público de municipios de España con código INE (CNIG o un repositorio público) filtrado por 22, 44 y 50. Si tampoco, las comarcas de Aragón desde opendata. |
| Los nombres no cuadran con la geometría | Normalizar: minúsculas, sin tildes, quitar artículos «(La)» y los bilingües «/». Si sigue fallando más del 5 %, **pasar a comarca**. |
| No hay riesgo por municipio | Si viene en polígonos sin geopandas: hacer el cruce una vez en Colab (allí geopandas viene instalado) y exportar a CSV. Si no hay datos de riesgo: `riesgo_n` = frecuencia de años con algún incendio (proporción de años con ≥1 siniestro), avisándolo en las slides. |
| No hay vegetación por municipio | Proxy: proporción histórica de ha arboladas afectadas sobre el total. Si tampoco, quitarla y repartir los pesos 0.5 / 0.5. |
| No hay causas ni meses | Esas gráficas se cambian por: concentración (curva tipo Pareto: «el X % de municipios suma el Y % de incendios»), ha por siniestro (años de grandes incendios) y arbolada frente a no arbolada. |
| El GeoJSON pesa demasiado y el mapa va lento | Simplificar en mapshaper al 5–10 %. `@st.cache_data` en las cargas. |
| Falla la instalación en Windows | `python -m venv .venv` y `pip install pandas plotly streamlit`. Si no, Python de Anaconda. Si tampoco, la app se ejecuta desde Colab y se enseña el vídeo. |
| La demo falla en directo | La app ya está abierta antes de salir. Si se cae o se queda colgada, en menos de 10 s se pasa al **vídeo** de las slides sin dar explicaciones. Hay capturas en las slides en cualquier caso. |
| Hay un dato que no se entiende | Se marca como limitación en las slides y en el README («2024–2025 son provisionales») y se sigue. |

---

## 6. Guion de la presentación (5 min, 7 slides)

| Tiempo | Slide | Contenido | Material |
|---|---|---|---|
| 0:00–0:30 | 1. Portada | «¿Dónde prevenir primero?», equipo y una frase de gancho | Captura del mapa a pantalla completa |
| 0:30–1:00 | 2. Problema | Cifra potente: nº de incendios y ha desde 1995. «Los recursos de prevención son limitados: hay que decidir dónde.» | Gráfica de evolución anual (siniestros y ha) |
| 1:00–1:45 | 3. Qué dicen los datos | 2 hallazgos: concentración («el X % de municipios suma el Y %») y años de grandes incendios | Curva de concentración y top 15 municipios |
| 1:45–2:15 | 4. Solución | Fórmula del índice con iconos de sus 3 fuentes. Por qué usamos log y pesos ajustables | Esquema de la fórmula y logos o nombres de las fuentes |
| 2:15–3:30 | **Demo en vivo** | Mapa → elegir un municipio del top → desglose y acción → mover el peso del riesgo y ver cómo cambia el ranking | App (o vídeo de respaldo) |
| 3:30–4:20 | 5. Uso y crecimiento | Quién lo usa: técnicos de medio ambiente, comarcas y ayuntamientos al planificar su campaña. Cómo crece: vista para ciudadanos, meteorología en tiempo real y actualización anual automática | Mockup sencillo de la vista para ciudadanos (una captura retocada) |
| 4:20–5:00 | 6. Cierre + 7. Fuentes | Una frase final. Fuentes oficiales con CC BY 4.0. QR al repo | QR de GitHub y lista de fuentes |

Ensayo de 18:15 a 19:00: dos pasadas cronometradas. Una sola persona hace la demo (P1). P4 hace la introducción y el cierre.

---

## 7. README (para el portfolio)
1. Título, una línea de descripción y un GIF de la demo.
2. **El problema**, en 3 líneas.
3. **Cómo funciona**: la fórmula del índice, la normalización y las decisiones tomadas (por qué log, por qué los últimos 10 años).
4. **Datos**: tabla con fuente, organismo, URL, licencia (CC BY 4.0) y fecha de descarga.
5. **Ejecutar en local**: `python -m venv .venv`, `pip install -r requirements.txt`, `streamlit run app.py`.
6. Estructura del repo.
7. **Limitaciones**: datos provisionales, proxies usados y que el índice es orientativo.
8. Trabajo futuro: vista para ciudadanos, meteorología y comarcas.
9. Equipo, contexto (Datatón Aragón Open Data, EINA-UNIZAR, 3/12/2026) y licencia MIT.

---

## Verificación (18:00–18:15)
- [ ] Con el wifi desactivado: `streamlit run app.py` arranca y el mapa, el panel y los sliders funcionan.
- [ ] Probado en 3 municipios: uno del top, uno sin incendios y uno con «..» (no puede petar).
- [ ] La suma de siniestros de Aragón en el CSV coincide con el total del IAEST de un año concreto.
- [ ] El notebook pasa «Restart & Run All» sin errores.
- [ ] Vídeo de la demo grabado y metido en las slides. Capturas en `assets/`.
- [ ] `git commit` final con README y fuentes.

## Primer paso tras aprobar
Crear `C:\Users\Mario\dev\dataton-incendios`, mover la sesión allí, `git init`, copiar este PLAN.md y empezar la exploración: descargar y abrir el histórico del IAEST y buscar la geometría municipal.
