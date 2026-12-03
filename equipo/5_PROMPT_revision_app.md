# Prompt para el Claude de la app: revisión final antes de congelar

Copia lo que hay debajo de la línea y pégalo en la sesión de Claude Code que está haciendo la app.

---

Antes de congelar la app, quiero que hagas una revisión final. Ya se ha hecho una prueba automática de la app (con `streamlit.testing.v1.AppTest`). Resultado: **arranca en unos 3 s, cada recarga tarda 0,85 s y no hay ninguna excepción en las 37 zonas** (Aragón, 3 provincias y 33 comarcas), ni con el municipio n.º 1, uno sin incendios o Ejea, ni con los pesos todos a 0 o solo vegetación. Además, los totales de 2021–2023 coinciden con el IAEST. Así que **no reescribas nada que funcione**: haz solo los cambios de abajo, en este orden, y para cada uno di qué has cambiado.

## 1. Imprescindible (que no falle en la demo)

1. **Commit ya.** `src/estilo.py` y `.streamlit/` no están en git, y `app.py` hace `import estilo`: si alguien clona el repo, la app no arranca. Añádelos y haz un commit de todo lo que hay ahora, antes de tocar nada más, como punto de vuelta atrás.
2. **Fija las versiones en `requirements.txt`.** Ahora solo pone `streamlit`, sin versión, y la app usa `use_container_width`, que Streamlit avisa que va a quitar. Con una instalación nueva podría romperse. Pon exactamente las versiones instaladas en `.venv`: `streamlit==1.68.0`, `pandas==3.1.2`, `plotly==7.2.0`, `pydeck==0.9.3` y `numpy==2.5.5`. `jupyter` puede quedarse, sin versión, en una línea comentada aparte. No cambies `use_container_width` por `width` ahora: con la versión fijada funciona, y no es momento de tocarlo.
3. **Prueba sin internet de verdad**, con el wifi desactivado: el mapa (pydeck), las gráficas y los tipos de letra. Si algo carga desde una CDN, dímelo.
4. **Haz que la acción recomendada salga del tipo de municipio, no de la componente dominante.** Ahora la ficha («Qué hacer primero») usa `dominante`, y la gráfica de los 4 tipos usa los cuadrantes. Hay **33 municipios del cuadrante «Arde aunque el riesgo sea bajo» cuya ficha recomienda otra cosa**, así que en la demo la ficha y la gráfica pueden contradecirse. Calcula el tipo (`tipo`) en `src/indice.py`, con el mismo corte por la mediana que usa la app, y saca de ahí `accion`, con textos que coincidan con las etiquetas de los cuadrantes:
   - Arde y es de riesgo: prioridad máxima, con vigilancia y prevención estructural a la vez.
   - Arde aunque el riesgo sea bajo: causas humanas, así que control de quemas agrícolas, vigilancia y concienciación.
   - No arde, pero es de riesgo: prevención estructural (franjas perimetrales, desbroces, pastoreo).
   - Ni arde ni es de riesgo: mantenimiento, no es la primera urgencia.

   Muestra el tipo en la ficha (debajo de la prioridad) y en la lista. Vuelve a generar `indice_prioridad.csv`.

## 2. Que la app diga lo mismo que las diapositivas

La presentación va a usar estas cifras. **Comprueba cada una con los datos y, si alguna no coincide, avísame en lugar de cambiarla en silencio:**

- **Puntos ciegos: 66 municipios** (los que están en el 20 % más alto del histórico y en el 40 % más bajo del riesgo oficial) suman el **29 % de los incendios de 2014–2023** y el 23 % de los de 2024–25. Ejemplos: Ejea, Monzón, Huesca, Sariñena y Alcañiz.
  - ⚠️ La app separa los 4 tipos por la **mediana**, y con ese corte salen 176 municipios en «Arde aunque el riesgo sea bajo», no 66. Encima de la gráfica de los 4 tipos, añade una frase o cifra destacada con la definición estricta: «**66 puntos ciegos**: riesgo oficial bajo y, aun así, el 29 % de los incendios», y resalta esos 66 puntos (por ejemplo, con un borde). Así la demo cuenta lo mismo que la diapositiva 4.
- **Validación:** el 20 % de municipios más prioritario concentra el **63 % de las hectáreas** de 2024–25 con los pesos 0,4/0,4/0,2.
- **Concentración:** 87 municipios (el 12 %) suman la mitad de los incendios de 2014–2023.

## 3. Pesos por defecto (decide Mario: pregúntale antes de cambiarlo)

Con los pesos actuales, en la pestaña «Método y fiabilidad» el índice queda **por debajo de «Solo histórico» en número de incendios** (32 % frente a 54 %). Un jurado lo verá. Estas son las alternativas, medidas con 2024–25:

| Pesos (hist./riesgo/veg.) | % de incendios | % de hectáreas |
|---|---|---|
| 0,4 / 0,4 / 0,2 (actual) | 32 % | 63 % |
| **0,5 / 0,4 / 0,1** | 42 % | **71 %** |
| 0,6 / 0,3 / 0,1 | 48 % | 68 % |

Además, riesgo y vegetación tienen una correlación de 0,82 entre sí, así que con 0,4 + 0,2 se cuenta dos veces casi lo mismo. **Si Mario dice que sí**, cámbialo **en un único sitio**. Ahora hay tres copias: `PESOS_DEFECTO` en `src/indice.py`, `ESCENARIOS["Equilibrado"]` en `app.py` y el texto fijo «Pesos por defecto: 0,4, 0,4 y 0,2» en la pestaña «Método». Haz que la app use `PESOS_DEFECTO`, que el texto se genere a partir de él, y vuelve a generar `indice_prioridad.csv` y el notebook.

## 4. Detalles pequeños (solo si sobra tiempo)

- `validacion_temporal()` lee `historico_municipio.csv` en cada llamada, y la pestaña «Método» la llama 3 veces en cada recarga (en Streamlit, todas las pestañas se ejecutan siempre). Pásale el histórico ya cargado o usa `@st.cache_data`.
- Si el usuario mueve un slider a mano, el control «Criterio de prioridad» sigue marcando «Equilibrado». Haz que se desmarque o que muestre «Personalizado».
- En «Estadísticas de la zona», si una zona tiene 0 incendios, la frase de concentración saldría por encima del 100 %. Protégelo.

## 5. Verificación final (dime el resultado de cada punto)

- [ ] `git clone` del repo en una carpeta temporal → `pip install -r requirements.txt` en un venv nuevo → `streamlit run app.py` arranca.
- [ ] Con el wifi apagado: mapa, ficha, sliders y las 3 pestañas funcionan.
- [ ] Recorrido de la demo, tal cual se hará: mapa → **Ateca** (arde y es de riesgo) → **Ejea de los Caballeros** (punto ciego) → mover un peso y ver cómo cambia el ranking. La ficha y la gráfica de los 4 tipos dicen lo mismo en los dos municipios.
- [ ] El notebook pasa «Restart & Run All» sin errores y sus cifras coinciden con la app.
- [ ] Capturas en `assets/`: mapa completo, ficha de Ateca, ficha de Ejea y gráfica de los 4 tipos.
- [ ] Las cifras de la sección 2 son las que salen en la app, o me has avisado de cuáles no coinciden.
- [ ] Commit final.

No añadas funciones nuevas fuera de esta lista. A partir de ahora, solo arreglos.
