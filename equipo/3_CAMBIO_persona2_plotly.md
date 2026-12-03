# Persona 2: CAMBIO de plan, gráficas interactivas en Plotly

En vez de PNG con matplotlib, ahora haces **funciones que devuelven figuras de Plotly**. Mario las mete en la app con `st.plotly_chart(fig)`, y tú las exportas a PNG o HTML para las slides.
**Ojo:** `st.plotly_chart` NO carga ficheros `.html`. Necesita el objeto figura. Por eso hacemos funciones.

## Qué te pasa Mario
- `src/estilo.py`: el estilo común, con colores, fuente y formato español. Cópialo en tu carpeta `src/`. **No lo cambies**: así todo encaja con la app.
- Ya tienes los 5 CSV en `data/processed/`.

## Pega esto a tu Claude Code (en la misma conversación de antes)
```
Cambio de plan: en vez de PNG con matplotlib, quiero las gráficas en PLOTLY como FUNCIONES
que devuelvan figuras, para meterlas en una app Streamlit con st.plotly_chart(fig).

1. pip install plotly kaleido
2. Hay un fichero src/estilo.py con el estilo común. Haz "import estilo" al principio de
   src/graficas.py: registra una plantilla de Plotly por defecto. NO definas colores ni fuentes
   tuyos: usa estilo.ACENTO, estilo.ACENTO_OSCURO, estilo.NEUTRO, estilo.VERDE, estilo.ESCALA y
   estilo.COLORES_FACTOR. Llama a estilo.pie_fuente(fig) en cada figura. Nada de emojis.
3. Crea src/graficas.py con UNA FUNCIÓN POR GRÁFICA. Cada función recibe DataFrames ya leídos
   (no lee ficheros) y devuelve un plotly.graph_objects.Figure. Firmas exactas:
     evolucion_anual(ar: DataFrame) -> Figure              # historico_aragon.csv     (G1)
     estacionalidad(meses: DataFrame) -> Figure            # meses_provincia.csv      (G2)
     causas(causas: DataFrame) -> Figure                   # causas_aragon.csv        (G3)
     concentracion(indice: DataFrame) -> Figure            # indice_prioridad.csv     (G4)
     top_municipios(indice: DataFrame, n=15) -> Figure     # indice_prioridad.csv     (G5)
     historico_vs_riesgo(indice: DataFrame) -> Figure      # indice_prioridad.csv     (G6, la más importante)
   Mismo contenido que te pedí antes para G1-G6, pero interactivas: tooltips en español con
   formato de miles 1.234 y los títulos diciendo la conclusión. Altura 420 px, sin width fijo
   (se adapta al contenedor). G3 es una sola figura: el desglose de negligencias va en
   make_subplots o como segunda figura causas_detalle(causas).
4. Crea src/exportar.py, que lea los CSV de data/processed/, llame a cada función y guarde
   assets/G1...G6.png (fig.write_image, 1920x1080, scale=1) y assets/G1...G6.html
   (fig.write_html, include_plotlyjs="cdn") para las slides. Ejecútalo y revisa las PNG.
5. Antes de dármelo, comprueba que "python -c 'import sys; sys.path.insert(0,\"src\"); import graficas'"
   funciona y que cada función se ejecuta sin errores con los CSV.
```

## Entregas
| Hora | Qué |
|---|---|
| **17:35** | `src/graficas.py` (aunque falte alguna función) → a Mario |
| **17:50** | Versión final de `graficas.py` → a Mario. PNG → a la persona de las slides |
