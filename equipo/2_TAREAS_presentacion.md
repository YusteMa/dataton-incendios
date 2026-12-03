# Persona 3: presentación (Google Slides) y control del tiempo

## Tu papel
1. **Montas las slides** siguiendo el guion (abajo).
2. **Controlas el tiempo.** Si alguien lleva más de 15 minutos bloqueado, dices «plan B».
3. **Haces la introducción y el cierre** en la presentación. Mario hace la demo.

## Calendario
| Hora | Qué |
|---|---|
| Ya | Esqueleto de las 7 slides con títulos, la portada y la slide de fuentes (abajo te pongo las fuentes) |
| 17:15 | Recibes de la persona 2 las gráficas G1, G3, G4 y G6 y las pones en las slides 2, 3 y 4 (el resto llega a las 17:45) |
| 17:45 | Pides a Mario capturas de la app (mapa, panel de municipio y sliders) para las slides 1, 4 y 5 |
| 18:00 | Mario graba un vídeo de la demo de unos 90 s y lo metes en la slide de la demo como respaldo |
| 18:15–19:00 | Cerrar y **2 ensayos cronometrados** (5:00 máx.) |

## Cifras ya calculadas y comprobadas (puedes usarlas ya)
- **10.502 siniestros y 83.429 ha** quemadas en Aragón entre 1995 y 2023. El peor año fue **2022, con 21.532 ha**.
- **El 68 % de los siniestros tiene causa humana** (51 % negligencias y accidentes, 16 % intencionados). **El 22 % se debe a rayos** (2001–2025).
- **Junio–agosto suman el 43 %** de los siniestros y **febrero–marzo otro 24 %**.
- **El 12 % de los municipios (87) concentra la mitad** de los siniestros de 2014–2023.
- ⭐ **Hallazgo estrella:** *donde más ha ardido NO coincide con donde el riesgo oficial es mayor* (correlación 0,04). Por eso hace falta un índice que combine ambos. Este es el argumento de la slide 4.
- Resultado: **210 municipios con prioridad alta o muy alta**. Las comarcas más prioritarias son **Matarraña, Gúdar-Javalambre, Aranda y Bajo Aragón-Caspe**. El municipio n.º 1 es **Ateca** (gran incendio de 2022).

## Guion (5 min)
| Tiempo | Slide | Qué se dice | Qué lleva |
|---|---|---|---|
| 0:00–0:30 | 1. Portada | «¿Dónde prevenir primero?» Equipo y una frase gancho | Captura del mapa a pantalla completa |
| 0:30–1:00 | 2. Problema | Cifra potente (siniestros y ha desde 1995). «Los recursos de prevención son limitados: hay que decidir dónde.» | G1 evolución anual |
| 1:00–1:45 | 3. Qué dicen los datos | Concentración (pocos municipios suman la mayoría), estacionalidad y causa humana | G4 Pareto + G3 causas (G2 meses si cabe) |
| 1:45–2:15 | 4. Solución | Índice = 0,4·histórico + 0,4·riesgo + 0,2·vegetación, con pesos ajustables | G6 (histórico frente a riesgo) + fórmula + G7 (top 10 desglosado) |
| 2:15–3:30 | **Demo (Mario)** | Mapa → municipio del top → desglose y acción → mover un peso | App en vivo o vídeo de respaldo |
| 3:30–4:20 | 5. Uso y crecimiento | Quién lo usa: técnicos forestales, comarcas y ayuntamientos al planificar la campaña. Cómo crece: vista ciudadana «¿tu pueblo está en riesgo?», meteorología en tiempo real y actualización anual | Mockup sencillo de la vista ciudadana |
| 4:20–5:00 | 6. Cierre + 7. Fuentes | Frase final y QR del repo | Lista de fuentes |

## Fuentes (para la slide 7). Todas son oficiales y públicas
- **IAEST, Gobierno de Aragón:** «Incendios forestales y superficie forestal afectada por municipios, comarcas y provincias», 1995–2025 (tabla 141201A03). Fuente original: Departamento de Medio Ambiente y Turismo.
- **IAEST:** incendios por meses (141201A01) y causas de los incendios (141201B01 hasta 2020 y 141201B02 desde 2021).
- **IDEAragon (GeoServer, Gobierno de Aragón):** límites municipales (`VISOR2D:Municipio`).
- **IDEAragon:** Clasificación del Riesgo de Incendio Forestal (`VISOR2D:zar_incendio`, tipos 1–7).
- **IDEAragon:** CORINE Land Cover 2018 (`VISOR2D:CLC2018_N3`), usado para calcular el % de bosque y matorral.
- Portal: opendata.aragon.es. Licencia **CC BY 4.0**.

## Ideas para que puntúe (criterios: idea, adecuación, solución, uso de datos e innovación)
- **Uso de datos:** decir en voz alta que **cruzamos 3 fuentes oficiales** y que comprobamos que los datos cuadran (la suma de los municipios coincide con el total de Aragón).
- **Innovación:** el índice es **transparente y ajustable**: el técnico decide los pesos y ve por qué cada municipio sale prioritario.
- Una idea por slide, poco texto y números grandes.
