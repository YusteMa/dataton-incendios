# Para el compañero con Claude Pro
**Qué hacer:** abre un chat nuevo en claude.ai, **adjunta estos 4 CSV** (te los pasa Mario) y pega TODO el bloque de abajo.
- `historico_aragon.csv`
- `historico_municipio.csv`
- `meses_provincia.csv`
- `causas_aragon.csv`

**Entregas:**
- **17:20:** la versión 1, es decir, las PNG y las cifras clave. Se las pasas a Mario y a la persona de las slides.
- **17:50:** la versión final.
- **18:00:** congelar, no se cambia nada más.

---

```
Contexto: estamos en un datatón de Aragón Open Data sobre incendios forestales. Nuestro
proyecto es "¿Dónde prevenir primero?": un mapa de prioridad de prevención por municipio.
Necesito las GRÁFICAS DEL HISTÓRICO y las CIFRAS CLAVE para una presentación de 5 minutos.
Tengo poco tiempo: hazlo directo, sin preguntarme, y si algo no cuadra dímelo en una línea.

Te adjunto 4 CSV (fuente: Instituto Aragonés de Estadística / Gobierno de Aragón, CC BY 4.0):
1. historico_aragon.csv: Aragón total por año. Columnas: anio, provisional (bool),
   siniestros, ha_total, ha_arbolada, ha_no_arbolada. Años 1995-2025; 2024 y 2025 son PROVISIONALES.
2. historico_municipio.csv: lo mismo por municipio (731 municipios). Columnas: cod_ine (texto,
   5 dígitos, léelo como str), municipio, comarca, provincia, sup_km2, anio, provisional,
   siniestros, ha_total, ha_arbolada, ha_no_arbolada. Vacío = sin dato.
3. meses_provincia.csv: anio, provisional, mes, n_mes (1-12), territorio (Aragón/Huesca/Teruel/
   Zaragoza), indicador, valor. Usa indicador == "Número de siniestros" y territorio == "Aragón".
4. causas_aragon.csv: anio (2001-2025), provisional, territorio, causa_original, grupo, subgrupo,
   siniestros. "grupo" ∈ {Rayo, Negligencias y accidentes, Intencionado, Desconocida, Reproducido};
   "subgrupo" desglosa las negligencias. Usa territorio == "Aragón".

Haz estas gráficas con matplotlib, en PNG de 1600x900 px (dpi 200, fondo blanco), con textos en
español, título que diga la CONCLUSIÓN (no solo qué se muestra) y pie "Fuente: IAEST - Gobierno de
Aragón (CC BY 4.0)". Usa una paleta coherente de tonos fuego (naranja/rojo) y gris para el contexto.
Letra grande: se va a proyectar.

G1_evolucion_anual.png: barras de nº de siniestros por año + línea de ha afectadas (eje secundario),
    1995-2025. Marca 2024-2025 como provisionales (barras con trama o más claras). Anota el peor año
    en hectáreas.
G2_estacionalidad.png: siniestros por mes (suma o media de todos los años disponibles), Aragón.
    Resalta los meses pico.
G3_causas.png: reparto por "grupo" de causa (barras horizontales ordenadas, con %), 2001-2025,
    y al lado o debajo el desglose de "Negligencias y accidentes" por "subgrupo".
G4_concentracion.png: curva de Pareto de municipios por nº de siniestros acumulados 2014-2023
    (los 10 últimos años cerrados). Eje X: % de municipios (ordenados de más a menos), eje Y: % de
    siniestros acumulados. Anota "el X % de los municipios concentra el 50 % / 80 % de los
    incendios".
G5_top15_municipios.png: top 15 municipios por siniestros 2014-2023 (barras horizontales),
    con la comarca entre paréntesis.

Después dame, en una lista corta y copiable para las slides:
- Total de siniestros y de hectáreas 1995-2025 (indicando que 2024-25 son provisionales).
- Peor año en siniestros y peor año en hectáreas.
- Mes o meses pico y su % del total.
- % de incendios por causa humana (negligencias + intencionados) frente a rayo.
- La frase de concentración de G4.
- 3 frases-titular (máx. 12 palabras) para la slide "Qué dicen los datos".

Por último, dame el script completo de Python que genera las 5 PNG desde los CSV (lo meteremos en
el repo como src/graficas_png.py), con rutas relativas data/processed/*.csv y salida en assets/.
```

---
**Si Claude se atasca o tarda más de 15 minutos con una gráfica, se salta y se pasa a la siguiente.** Las imprescindibles son G1, G3 y G4.
