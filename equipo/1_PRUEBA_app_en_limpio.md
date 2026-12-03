# Prueba de la app en un ordenador limpio (3-12-2026)

**Resultado: funciona.** No se ha cambiado nada del código ni de las versiones.

## Qué se hizo
1. Entorno virtual nuevo en `.venv` con **Python 3.12** (Mario usa 3.14).
2. `pip install -r requirements.txt` con las versiones fijadas: streamlit 1.68.0, pandas 3.1.2, plotly 7.2.0, pydeck 0.9.3, numpy 2.5.5 y pillow 13.0.0. Se instaló sin errores.
3. `streamlit run app.py`: arranca sin errores.

## Qué se ve
- Mapa de Aragón coloreado: sí
- Lista de prioridades (Ateca n.º 1): sí
- Ficha del municipio: sí
- Gráfica «Cuatro tipos de municipio»: sí
- Pestañas «Estadísticas de la zona» y «Método y fiabilidad»: sí

## Avisos (no rompen nada)
- **El fondo del mapa (CARTO/OSM) necesita internet.** Sin conexión, los municipios coloreados salen igual, pero sin el mapa base debajo. Hay que llevar internet a la demo, o tener el vídeo de respaldo.
- En la consola salen avisos de Streamlit porque `use_container_width` está obsoleto. Son solo avisos y no afectan a la app.
