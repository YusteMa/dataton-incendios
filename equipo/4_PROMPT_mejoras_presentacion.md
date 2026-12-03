# Prompt para Claude: mejorar la presentación (para Julio)

Copia todo lo que hay debajo de la línea y pégalo en Claude junto con el archivo `presentacion_incendios.pptx`.

---

Te adjunto `presentacion_incendios.pptx`, la presentación de nuestro equipo para el Datatón Aragón Open Data (reto de incendios forestales). Dura 5 minutos y tiene una demo en directo de una app. Quiero que me devuelvas **una copia editada** (`presentacion_incendios_v2.pptx`) con los cambios de abajo.

## Reglas
- **Mantén el diseño tal cual**: colores, tipografías, tamaños, posiciones y el estilo de las tarjetas. Solo cambia textos y cifras, y añade elementos copiando el estilo de los que ya existen.
- **Actualiza las notas del orador** de cada diapositiva que cambies, con el mismo formato (tiempo, quién habla, [CLIC]) y respetando los tiempos totales: 5:00 como máximo.
- No toques los marcadores pendientes (nombre del equipo, capturas de la app, QR, vídeo): los rellenamos nosotros.
- No inventes cifras. Usa solo las de este mensaje o las que ya están en la presentación.
- Al final, dime en una lista qué has cambiado en cada diapositiva.

## La idea que tiene que contar la presentación
La mayoría de equipos harán «un mapa de dónde ha ardido». Nosotros nos diferenciamos con tres cosas:
1. **Un hallazgo:** el mapa oficial de riesgo mide el combustible forestal, pero la mayoría de incendios tienen causa humana (quemas agrícolas). Por eso hay municipios agrícolas que arden mucho y que el mapa oficial considera de riesgo bajo: **los puntos ciegos**.
2. **Una solución:** un índice que combina lo que ha ardido con el riesgo oficial y la vegetación, transparente y con pesos ajustables.
3. **Una prueba:** comprobamos que el índice acierta con años que no había visto.

La historia debe avanzar así: diap. 3 (el 68 % es causa humana, la primera las quemas agrícolas) → diap. 4 (por eso el mapa oficial no ve dónde arde: los puntos ciegos) → diap. 5 (nuestro índice combina las dos cosas y acierta) → demo → uso → cierre.

## Cifras nuevas (comprobadas con los datos)
- **Puntos ciegos:** **66 municipios** (el 9 %) que el mapa oficial considera de riesgo bajo suman el **29 % de los incendios de 2014–2023**. En 2024–2025 siguen sumando el 23 %. Los principales son **Ejea de los Caballeros, Monzón, Huesca, Zaragoza, Alcañiz, Zaidín y Sariñena**.
  - Definición, para las notas y por si preguntan: municipios en el 20 % más alto del factor histórico y en el 40 % más bajo del riesgo oficial.
- **Validación:** con el 20 % de municipios con mayor índice (146 de 731), el índice cubre el **63 % de las hectáreas que ardieron en 2024–2025**, años que el índice no usa (solo usa 2014–2023). Al azar sería el 20 %.
  - ⚠️ Mario puede cambiar los pesos por defecto a 50 % histórico, 40 % riesgo y 10 % vegetación. En ese caso la cifra pasa a ser **71 %**. Pon 63 % y los pesos actuales, y deja en las notas: «si Mario cambia los pesos a 50/40/10, poner 71 %».
- **Concentración (ya está en la diap. 3):** 87 municipios (el 12 %) suman la mitad de los incendios de 2014–2023.
- **Detalle técnico:** las capas de riesgo (1,18 millones de polígonos) y de vegetación se agregaron por municipio sin descargarlas, pidiéndolas como imagen al servidor WMS de IDEAragon.

## Cambios por diapositiva

**Diap. 2 (El problema).** El título dice «83.429 hectáreas quemadas desde 1995», pero la cifra es de 1995–2023. Cámbialo a «83.429 hectáreas quemadas entre 1995 y 2023».

**Diap. 4 (El hallazgo).** Es la más importante.
- El título se mantiene (o «El mapa oficial no ve dónde arde»).
- Sustituye la cifra grande «0,04» por **«66 municipios»**, con el texto: «con riesgo oficial bajo suman el 29 % de los incendios». Debajo, en pequeño: «Ejea, Monzón, Huesca, Sariñena, Alcañiz… Zonas agrícolas: quemas, no bosque».
- La correlación de 0,04 pasa a las notas, como dato de apoyo si preguntan.
- La gráfica marca Ateca, Nonaspe, Beceite y Agüero, que son altos en las dos cosas y **contradicen el mensaje**. Persona 2 regenerará la gráfica G6 con los puntos ciegos marcados. Mientras tanto, deja la imagen como está y añade en las notas: «sustituir por G6 con los puntos ciegos marcados».
- Notas nuevas, unos 25 s: «¿Recordáis que la primera causa son las quemas agrícolas? Pues el mapa oficial de riesgo mide el bosque, no dónde se queman los rastrojos. Hay 66 municipios que según el mapa oficial tienen riesgo bajo… y suman casi un tercio de los incendios. Son nuestros puntos ciegos: Ejea, Monzón, Sariñena…».

**Diap. 5 (La solución).**
- La gráfica del top 10 (G7) no se lee al proyectarla. Quítala o redúcela, y en su lugar pon una **cifra grande de validación**: «**63 %** de las hectáreas quemadas en 2024–25 estaban en el 20 % de municipios que el índice marca como prioritarios». Texto pequeño: «años que el índice no había visto · al azar sería el 20 %».
- De las dos tarjetas, deja «Transparente» y cambia «Ajustable» por «**Acierta**», o fusiónalas: «Transparente y ajustable: el técnico ve por qué sale cada municipio y cambia los pesos».
- Añade una línea pequeña: «Comprobado: la suma de los municipios coincide con el total de Aragón».
- Ajusta las notas para que digan la validación en voz alta. Es nuestro mejor argumento frente a otros equipos.

**Diap. 6 (Demo).** Cambia el paso 2, «Un municipio del top», por «**Dos municipios: Ateca y Ejea**». En las notas: «Ateca: arde y tiene riesgo, así que la prioridad es máxima. Ejea: arde mucho, pero el mapa oficial no lo ve, así que necesita otra acción (control de quemas agrícolas, no desbroces)».

**Diap. 7 (Uso y futuro).**
- «HOY»: deja como protagonista al **técnico de prevención** que planifica la campaña antes del verano («dónde actuar primero y con qué tipo de prevención»). Comarcas y ayuntamientos quedan como secundarios («reciben la ficha de su municipio»).
- «MAÑANA»: quita «Meteorología en tiempo real», porque ya lo hace AEMET y es otro proyecto. Deja «Actualización automática cada año con los datos nuevos del IAEST» y la vista ciudadana, y añade «Ficha por municipio para el ayuntamiento».
- En la maqueta del móvil, cambia «¿Tu pueblo está en riesgo?» por «**¿Qué puedo hacer en mi pueblo?**» y quita el bloque grande «Prioridad muy alta», porque asusta. Deja «Qué puedes hacer» como protagonista y, si cabe, una línea pequeña «Ateca · prioridad n.º 1 de 731».

**Diap. 8 (En resumen).**
- Cambia la cifra grande «210 municipios con prioridad alta o muy alta» (casi un tercio de Aragón, así que no transmite que estemos priorizando) por **«66 puntos ciegos»** o por la de validación (**«63 %»** de lo quemado en el 20 % de municipios). Elige la que no se repita con la diapositiva anterior. Si la de la diap. 5 es la validación, aquí pon los puntos ciegos.
- Mantén las comarcas, Ateca n.º 1 y la frase final «Mismos recursos. Primero, donde más falta hacen.».

**Orden: diap. 8 ↔ 9.** La de «Datos» va ahora después de la frase final, y la frase final tiene que ser lo último que se diga. **Mueve la diap. 9 (Datos) delante de la 8 (En resumen)**, y añade en ella la línea técnica: «1,18 millones de polígonos de riesgo agregados por municipio». Ajusta los tiempos de las notas para que el total siga siendo 5:00. Si no cabe en tiempo, pásala al anexo y enlázala desde «¿Preguntas?». Comprueba que los botones e hipervínculos internos («¿Preguntas?», «Plan B», «Volver»…) siguen llevando a la diapositiva correcta después de reordenar.

**Diap. 11 (Anexo del índice).** Añade una tercera línea de resultado: «Validación: con el 20 % de los municipios cubre el 63 % de las hectáreas quemadas en 2024–25». En las notas, añade la definición de puntos ciegos (ver arriba) para responder preguntas.

## Comprobación final
- Ningún texto se sale de su caja ni se solapa con otro.
- Las cifras son coherentes entre diapositivas (66, 29 %, 63 %, 87 y 12 %).
- Las notas suman 5:00 como máximo.
- Los hipervínculos internos funcionan.
