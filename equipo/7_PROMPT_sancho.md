# Sancho: probar la app en limpio, capturas, vídeo de respaldo y respuestas para el jurado

## Qué necesitas
- **`dataton-incendios_sancho.zip`**: Mario te lo pasa por Drive o USB. Es el repo completo (código, datos ya procesados, capturas y notebook). No hace falta internet para usar la app; solo para instalar las librerías.
- **Python 3.12 o más reciente** (Mario usa 3.14). Compruébalo con `python --version`.
- Claude Code en tu portátil.

## Cómo empezar
1. Descomprime el zip en una carpeta, por ejemplo `C:\dataton-incendios`.
2. Abre Claude Code **en esa carpeta**.
3. Copia lo que hay debajo de la línea y pégalo.

## Qué entregas y a quién
| Entrega | A quién | Para cuándo |
|---|---|---|
| Resultado de la prueba en limpio (funciona o qué falla) | Mario | Cuanto antes |
| `captura_4_cuatro_tipos_HD.png` | Julio (diapositiva 4) | Cuanto antes |
| `demo.mp4` (70–90 s) | Julio (diapositiva 13) | En cuanto esté |
| `equipo/8_PREGUNTAS_jurado.md` | Todo el equipo, para el ensayo | Antes del ensayo |

---

Estoy en un datatón (Aragón Open Data, reto de incendios forestales). Esta carpeta es el proyecto de mi equipo: una app de Streamlit (`app.py`) que ordena los 731 municipios de Aragón con un índice de prioridad de prevención de incendios. La app ya está terminada y **no hay que cambiar nada del código**. Necesito que me ayudes con 4 tareas, en este orden. Antes de empezar, lee `README.md`, `src/indice.py` y por encima `app.py` para entender el proyecto.

## Tarea 1. Probar que la app arranca en un ordenador limpio
Es la prueba de que la demo no fallará en otro equipo.
1. Crea un entorno virtual en `.venv` e instala `requirements.txt` **exactamente** (las versiones están fijadas).
2. Arranca la app con `streamlit run app.py`.
3. Comprueba que se ven el mapa de Aragón coloreado, la lista de prioridades, la ficha de un municipio, la gráfica de los «4 tipos de municipio» y las pestañas «Estadísticas de la zona» y «Método y fiabilidad». Si no puedes verlo tú, dime qué comprobar y te digo lo que veo.
4. Si algo falla al instalar o al arrancar, **no cambies el código ni las versiones**: dime el error exacto y qué lo causa, y se lo paso a Mario.

## Tarea 2. Captura en alta resolución de los 4 tipos
La captura actual (`assets/captura_4_cuatro_tipos.jpg`) solo tiene unos 800 px de ancho y se ve borrosa proyectada. Hay que repetirla:
- Navegador maximizado en una pantalla de al menos 1920 px de ancho y zoom del navegador al 100 %.
- En la pestaña «Planificar», baja hasta el bloque que empieza por **«66 puntos ciegos»** y su gráfica «Cuatro tipos de municipio, cuatro formas de prevenir». Que se vea Ejea de los Caballeros marcada (selecciónala en la lista si hace falta).
- La captura incluye desde el título «66 puntos ciegos» hasta el final de la gráfica, y nada de lo que hay encima.
- Guárdala como `assets/captura_4_cuatro_tipos_HD.png`. Dime cómo hacerla si no puedes tú: Win+Mayús+S y recorte rectangular.

## Tarea 3. Guion del vídeo de respaldo de la demo
Es el plan B si la app falla en directo: dura **70–90 s**, sin voz, grabado con la Xbox Game Bar (Win+Alt+R para empezar y parar). Escríbeme un guion paso a paso con tiempos para que lo grabe de una vez, con este recorrido exacto:
1. **0–15 s.** Mapa de Aragón en «Todo Aragón», con la lista de prioridades.
2. **15–35 s.** Clic en **Ateca** (n.º 1): ficha, tipo «Arde y es de riesgo», por qué está ahí y qué hacer.
3. **35–55 s.** Clic en **Ejea de los Caballeros**: es un **punto ciego** (arde mucho, pero el riesgo oficial es bajo) y la acción es el control de quemas agrícolas, no los desbroces. Baja un momento hasta la gráfica de los 4 tipos para que se vea marcada.
4. **55–80 s.** Cambiar el criterio de prioridad (o abrir «Pesos» y mover un deslizador) y ver cómo cambian el mapa y el ranking.

Incluye consejos para que quede bien: el ratón despacio, esperar un segundo después de cada clic, cerrar las notificaciones y no tener otras pestañas visibles. El vídeo se guarda en `Vídeos\Capturas`. Renómbralo a `demo.mp4`.

## Tarea 4. Respuestas para las preguntas del jurado
Crea `equipo/8_PREGUNTAS_jurado.md`: una lista de **unas 12 preguntas** que probablemente nos haga el jurado, cada una con una **respuesta de 1 o 2 frases** que se pueda decir en voz alta. Los criterios de evaluación son: idea, adecuación al tema, solución, uso de datos e innovación. **Comprueba cada cifra con los datos** (`data/processed/` y `src/indice.py`) antes de escribirla, y si alguna no te cuadra, dímelo.

Cifras que usamos en la presentación (todas comprobadas):
- 10.502 incendios y 83.429 ha quemadas en Aragón entre 1995 y 2023. En 2022 ardieron 21.532 ha.
- El 68 % de los incendios tiene causa humana. El 12 % de los municipios (87) suma la mitad de los incendios de 2014–2023.
- Índice = 40 % histórico (2014–2023, en escala logarítmica) + 40 % riesgo oficial (IDEAragon) + 20 % vegetación (CORINE 2018). Los pesos se pueden ajustar en la app.
- **Validación:** el 20 % de municipios más prioritario concentró el 63 % de las hectáreas quemadas en 2024–25, años que el índice no usa. Al azar sería el 20 %.
- **Puntos ciegos:** 66 municipios con riesgo oficial bajo (en el 40 % más bajo) y mucho histórico (en el 20 % más alto) suman el 29 % de los incendios de 2014–2023.
- La correlación entre lo que ha ardido y el riesgo oficial es de 0,04.

Preguntas que tienen que estar sí o sí:
1. **«Los puntos ciegos serán conatos agrícolas pequeños, ¿no?»** Es en parte verdad: suman el 29 % de los incendios pero solo el **11 % de las hectáreas** (unas 3,9 ha por incendio, frente a 12,4 en el resto). La respuesta tiene que reconocerlo y darle la vuelta: son más frecuentes y más pequeños, y precisamente por eso necesitan otra prevención (control de quemas y vigilancia, no desbroces). Además, el mapa oficial los considera de riesgo bajo.
2. «¿Por qué esos pesos y no otros?»
3. «¿Esto no existe ya? El Gobierno de Aragón ya tiene un mapa de riesgo.»
4. «¿Por qué no habéis usado inteligencia artificial o un modelo predictivo?»
5. «¿2024 y 2025 no son datos provisionales?»
6. «Riesgo y vegetación, ¿no miden lo mismo?» (su correlación es de 0,82; respuesta honesta: por eso la vegetación pesa solo un 20 % y el técnico puede bajarla).
7. «¿Quién lo usaría de verdad y para qué decisión?»
8. «¿Cómo se mantendría actualizado?»
9. «¿Cómo habéis cruzado el mapa de riesgo con los municipios sin descargar 1,18 millones de polígonos?»
10. «¿Qué limitaciones tiene?»

Añade 2 o 3 más que se te ocurran. Al final, pon una sección «Si no sabemos la respuesta», con una frase para salir del paso con honestidad.
