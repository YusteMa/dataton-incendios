# Persona 2: gráficas con Claude Code (en tu portátil)

## Qué haces
Generas las **gráficas para las slides** y compruebas las cifras. Mario ya tiene los datos, el índice y la app. Tú trabajas en paralelo en tu portátil, sin tocar su repo.

## Pasos
1. Crea una carpeta, por ejemplo `C:\dataton-graficas`, con una subcarpeta `data\processed\`.
2. Copia en `data\processed\` los **5 CSV** que te pasa Mario:
   - `historico_aragon.csv`
   - `historico_municipio.csv`
   - `meses_provincia.csv`
   - `causas_aragon.csv`
   - `indice_prioridad.csv`
3. Abre Claude Code en esa carpeta y pega el bloque de abajo.
4. Las PNG que salgan en `assets\` se las pasas a la persona de las slides **y** a Mario.

## Entregas
| Hora | Qué |
|---|---|
| **17:15** | G1, G3, G4 y G6, que son las imprescindibles |
| **17:45** | El resto y la versión final |
| **18:00** | Congelar: pasas `src/graficas_png.py` a Mario para meterlo en el repo |

**Regla:** si una gráfica se atasca más de 15 minutos, la saltas.

---

```
Contexto: datatón de Aragón Open Data sobre incendios forestales. Nuestro proyecto es
"¿Dónde prevenir primero?", un mapa de prioridad de prevención por municipio. Necesito las
GRÁFICAS para una presentación de 5 minutos. Hay poco tiempo: hazlo directo, sin preguntarme,
y si algo no cuadra dímelo en una línea.

Tienes 5 CSV en data/processed/ (fuente: IAEST e IDEAragon, Gobierno de Aragón, CC BY 4.0):
1. historico_aragon.csv: anio, provisional (bool), siniestros, ha_total, ha_arbolada,
   ha_no_arbolada. Años 1995-2025; 2024 y 2025 son PROVISIONALES.
2. historico_municipio.csv: cod_ine (léelo como str, 5 dígitos), municipio, comarca, provincia,
   sup_km2, anio, provisional, siniestros, ha_total, ha_arbolada, ha_no_arbolada. Vacío = sin dato.
3. meses_provincia.csv: anio, provisional, mes, n_mes (1-12), territorio, indicador, valor.
   Usa indicador.str.strip() == "Número de siniestros" y territorio == "Aragón".
4. causas_aragon.csv: anio (2001-2025), provisional, territorio, causa_original, grupo, subgrupo,
   siniestros. Usa territorio == "Aragón". "grupo" ∈ {Rayo, Negligencias y accidentes,
   Intencionado, Desconocida, Reproducido}; "subgrupo" desglosa las negligencias.
5. indice_prioridad.csv: una fila por municipio. cod_ine, municipio, comarca, provincia,
   siniestros_10a, ha_10a (suma 2014-2023), pct_riesgo_alto, pct_forestal, hist_n, riesgo_n,
   veg_n (factores normalizados 0-1), indice, ranking, nivel, dominante, accion.

Crea el entorno con: python -m venv .venv  y  .venv\Scripts\pip install pandas matplotlib
(estamos en Windows). Escribe src/graficas_png.py, que lea data/processed/*.csv y guarde en
assets/ cada gráfica como PNG de 1920x1080 (16:9, dpi 200). Ejecútalo y revisa tú mismo cada
PNG antes de darlo por bueno.

Estilo: textos en español, letra GRANDE (se proyecta), fondo blanco y paleta de tonos fuego
(#fdd0a2, #fd8d3c, #e6550d, #a63603, #5c1a00) con gris para el contexto. Cada gráfica lleva un
TÍTULO QUE DICE LA CONCLUSIÓN (no solo lo que se muestra) y el pie "Fuente: IAEST e IDEAragon,
Gobierno de Aragón (CC BY 4.0)". Sin bordes superior ni derecho.

G1_evolucion_anual.png: barras de siniestros por año + línea de hectáreas (eje secundario),
    1995-2025. 2024-2025 más claras y marcadas como provisionales. Anota 2022 (peor año en ha).
G2_estacionalidad.png: siniestros por mes (suma de todos los años), Aragón, con % sobre cada
    barra. Resalta junio-agosto y febrero-marzo.
G3_causas.png: barras horizontales con el % por "grupo" (2001-2025) y, al lado, el desglose de
    "Negligencias y accidentes" por "subgrupo".
G4_concentracion.png: curva de Pareto con siniestros_10a de indice_prioridad.csv. Eje X: % de
    municipios ordenados de más a menos; eje Y: % acumulado de siniestros. Anota los puntos del
    50 % y del 80 %.
G5_top15_municipios.png: top 15 municipios por siniestros_10a, en barras horizontales, con la
    comarca entre paréntesis.
G6_historico_vs_riesgo.png  ← LA MÁS IMPORTANTE: dispersión de los 731 municipios con
    x = riesgo_n e y = hist_n, color = indice (paleta fuego) y tamaño ∝ pct_forestal. Etiqueta los
    8 primeros por ranking. Título: "Donde más arde no es donde el riesgo oficial es mayor".
    Muestra en un recuadro la correlación de Spearman entre hist_n y riesgo_n.
G7_top10_prioridad.png: top 10 por "indice", en barras horizontales apiladas con la aportación
    de cada factor (0.4*hist_n, 0.4*riesgo_n, 0.2*veg_n) en 3 colores y leyenda: Histórico,
    Riesgo y Vegetación.

Comprueba que te salen estas cifras (ya calculadas por otra vía). Si alguna no coincide, avísame:
- 1995-2023: 10.502 siniestros y 83.429 ha; peor año en ha: 2022 (21.532 ha)
- Causas 2001-2025: negligencias 51,4 %, rayo 22,4 %, intencionado 16,5 %
- Meses: junio-agosto 43 %, febrero-marzo 24 %
- El 12 % de los municipios (87) concentra el 50 % de los siniestros 2014-2023
- 210 municipios con nivel "Alta" o "Muy alta"; n.º 1: Ateca

Al final, dame una lista corta y copiable con las cifras y 3 frases-titular (máx. 12 palabras)
para la slide "Qué dicen los datos".
```
