# Traspaso: seguir el trabajo en el Claude de Sancho

Mario se ha quedado sin créditos. Lo que queda del datatón se hace desde el portátil de Sancho.

## Para Sancho: cómo empezar (2 minutos)
1. Si no tienes el repo: `git clone https://github.com/YusteMa/dataton-incendios.git`
   Si ya lo tienes (o el zip descomprimido con `.git`): `git pull`
2. Si no hay `.venv`: `python -m venv .venv`, `.venv\Scripts\activate`, `pip install -r requirements.txt`
3. Abre Claude Code **en la carpeta del repo** y pega esto:

> Lee `equipo/9_TRASPASO_claude_sancho.md`, `README.md` y por encima `app.py` y `src/graficas.py`. Arranca la app con `streamlit run app.py` y dime cuando la tengas abierta. Luego seguimos con lo que te pida.

---

## Para Claude: estado del proyecto (3/12/2026, tarde)

App Streamlit (`app.py`) que ordena los 731 municipios de Aragón por prioridad de prevención de incendios. El índice está en `src/indice.py`. Las gráficas G1–G7 están en `src/graficas.py`, que es la misma fuente que las PNG de las slides (`src/exportar.py`). El README explica datos y método.

### Lo último que se hizo (commit "Interfaz: panel Mapa/Cuatro tipos/Ranking…")
- **Pestaña Planificar.**
  - Panel izquierdo con el selector **"Ver": Mapa · Cuatro tipos · Ranking**.
    - El mapa tiene **"Colorear por": Prioridad · Tipo de municipio · Puntos ciegos**.
    - Sobre el mapa salen los nombres del top 10, sin solaparse, y las capitales de provincia.
  - Columna derecha con **"Ficha del municipio | Lista de prioridades"**.
    - La ficha lleva los botones "← Puesto anterior / Puesto siguiente →".
    - Al pulsar un municipio en el mapa, el gráfico de los cuatro tipos, el ranking o la lista, se abre su ficha.
- **Gráficas dentro de la app.** Pasan por `graficas.para_web(fig)`, que hace lo siguiente:
  - Saca el título y el subtítulo a HTML, porque Plotly no parte el texto y se cortaba con el zoom del navegador.
  - Quita los desplegables de territorio, porque la zona ya se elige arriba.
  - Bloquea el zoom al arrastrar con `dragmode=False`. Solo G6 lleva `zoom=True`.
- **Pantallas estrechas.** Las columnas se apilan con CSS (`flex-wrap`, con selectores `.st-key-*` y `:has()`).
- **Comprobado** en el navegador a 1440 y 960 px. `python src/probar.py` da 0 errores.

### Trampas ya resueltas (no deshacer)
- **pydeck convierte los textos en funciones de deck.gl.** Para pasar un texto literal hay que ponerlo entre comillas: `character_set="'auto'"`. Sin las comillas, la capa de texto del mapa falla y no sale ningún nombre.
- **El mapa lleva el municipio en su `key`.** Así se rehace tras cada clic. Si la clave fuese fija, Streamlit deja todo el mapa atenuado mientras hay un municipio seleccionado.
- **En las gráficas en las que se puede pulsar, usar `dragmode=False` y no `fixedrange=True`.** Con `fixedrange`, Plotly no emite la selección y Streamlit no se entera del clic.
- **Cambiar de vista o de ficha.** Se hace con la marca `_ir_ficha` en `session_state` y `st.rerun()`. Un widget que ya se ha creado en la misma ejecución no se puede modificar.

### Pendiente o ideas (por orden de valor para la defensa)
1. **Rehacer las capturas.** `assets/captura_*.jpg` y las que pide `equipo/7_PROMPT_sancho.md` muestran la interfaz antigua. Faltan:
   - el mapa con la capa "Tipo de municipio";
   - la ficha de Ateca;
   - la ficha de un punto ciego (por ejemplo Ejea de los Caballeros o Híjar);
   - el ranking.
2. **`equipo/7_PROMPT_sancho.md` está desactualizado.** Dice que no hay que tocar el código y describe la ficha debajo del mapa.
3. **Ideas opcionales**, solo si sobra tiempo:
   - un enlace que se pueda compartir con `st.query_params`, por ejemplo `?muni=50297`;
   - un modo presentación (recorrido guiado);
   - una ficha imprimible en PDF.
4. **No tocar** `src/indice.py` ni los datos: los números de las slides salen de ahí.

### Archivos del equipo
- `equipo/6_PROMPT_presentacion_v3.md`: prompt de la presentación.
- `equipo/7_PROMPT_sancho.md`: tareas de Sancho (prueba en limpio, capturas, vídeo, preguntas del jurado).
- `assets/qr_repo.png`: QR del repositorio para las slides.
