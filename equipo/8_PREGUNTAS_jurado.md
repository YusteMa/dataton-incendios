# Preguntas probables del jurado (y qué responder)

Respuestas de 1-2 frases para decir en voz alta. Todas las cifras están comprobadas con `data/processed/` y `src/indice.py` (3-12-2026).
Criterios del jurado: **idea · adecuación al tema · solución · uso de datos · innovación**.

---

### 1. «Los puntos ciegos serán conatos agrícolas pequeños, ¿no?»
En parte sí: los 66 puntos ciegos suman el 29 % de los incendios, pero solo el 11 % de las hectáreas, con unas 3,9 ha por incendio frente a 12,4 en el resto. Justo por eso necesitan otra prevención (control de quemas y vigilancia, no desbroces), y el mapa oficial ni siquiera los marca: los considera de riesgo bajo.

### 2. «¿Por qué esos pesos y no otros?»
Histórico y riesgo pesan lo mismo (40 % cada uno) porque miden cosas distintas y casi no se parecen (correlación de 0,04). La vegetación pesa solo un 20 % porque se solapa con el riesgo. Además, la combinación funciona mejor que cada factor por separado: el 20 % más prioritario concentró el 63 % de las hectáreas de 2024-25, frente al 56 % usando solo el histórico y al 46 % usando solo el riesgo. Y el técnico puede ajustar los pesos en la app.

### 3. «¿Esto no existe ya? El Gobierno de Aragón ya tiene un mapa de riesgo.»
El mapa oficial dice dónde el territorio es peligroso, pero no dónde arde de verdad. Lo que ha ardido y el riesgo oficial casi no coinciden (0,04). Nosotros cruzamos los dos y lo bajamos a una lista de municipios ordenada, con el porqué y una acción concreta para cada uno.

### 4. «¿Por qué no habéis usado inteligencia artificial o un modelo predictivo?»
Porque la pregunta es dónde prevenir primero, no predecir el próximo incendio. Un técnico tiene que poder explicar por qué un pueblo va antes que otro, y un índice transparente lo permite. Aun así, lo hemos validado contra años que no usa y acierta bastante más que el azar.

### 5. «¿2024 y 2025 no son datos provisionales?»
Sí, y por eso no entran en el índice: los usamos solo para comprobarlo con años que no ha visto, como un examen. Son pocos datos (1.795 ha), pero aun quitando el mayor incendio (Nonaspe) el 20 % más prioritario se lleva el 52 % de las hectáreas, cuando al azar sería un 20 %.

### 6. «Riesgo y vegetación, ¿no miden lo mismo?»
En buena parte sí: su correlación es de 0,82, y lo reconocemos. Por eso la vegetación pesa solo un 20 % y el técnico puede bajarla a cero desde «Pesos».

### 7. «¿Quién lo usaría de verdad y para qué decisión?»
Los técnicos de prevención del Gobierno de Aragón y de las comarcas, al planificar la campaña: a qué municipios ir primero y con qué medida (vigilancia y control de quemas, o franjas y desbroces). La app descarga el plan de prioridades de su zona en CSV.

### 8. «¿Cómo se mantendría actualizado?»
Todo sale de datos abiertos oficiales con scripts que ya están hechos. Cuando el IAEST publica un año nuevo, se ejecutan cuatro comandos y el índice se recalcula solo. El siguiente paso sería meter la meteorología diaria.

### 9. «¿Cómo habéis cruzado el mapa de riesgo con los municipios sin descargar 1,18 millones de polígonos?»
Pedimos las capas al servidor de mapas de IDEAragon (WMS) como imagen, con un estilo propio que pinta cada clase de riesgo de un color exacto. Después contamos los píxeles de cada color dentro de cada municipio con Pillow, a 150 m por píxel, sin geopandas.

### 10. «¿Qué limitaciones tiene?»
- 2024-25 son provisionales y en 2012 no hay dato.
- El riesgo y la vegetación van a 150 m por píxel: valen para comparar municipios, no parcelas.
- Las causas solo se publican por provincia, no por municipio.
- El índice prioriza, no predice.

### 11. «¿Por qué Ateca es la número 1?»
Porque reúne las dos cosas: ha ardido mucho (22 incendios y unas 11.000 ha en 2014-2023) y el 69 % de su término está en riesgo alto. Es del tipo «Arde y es de riesgo», el de prioridad máxima.

### 12. «¿Por qué el histórico va en escala logarítmica?»
Porque un solo incendio enorme aplastaría todo lo demás: Ateca tiene unas 11.000 ha en diez años. Con el logaritmo cuentan tanto la frecuencia como el tamaño, y un municipio con muchos incendios pequeños no desaparece del mapa.

### 13. «¿Qué tiene de innovador?»
Demostramos con datos que donde arde y donde el riesgo oficial es alto no coinciden. A partir de eso clasificamos los 731 municipios en cuatro tipos, cada uno con su forma de prevenir. Los 66 puntos ciegos son municipios que hoy se escapan del mapa oficial.

### 14. «¿Por qué por municipio y no a más detalle?»
Porque el histórico de incendios se publica por municipio, y las campañas y los presupuestos de prevención se deciden por municipio y comarca. Es la escala en la que se toma la decisión.

---

## Si no sabemos la respuesta
> «Buena pregunta: no lo hemos medido. Con los datos que tenemos podríamos calcularlo, y lo apuntamos como siguiente paso.»

---

### Notas para el equipo: cifras que conviene tener claras
- **Validación:** el 63 % es de las **hectáreas**. En **número de incendios**, el 20 % más prioritario se llevó el **32 %** de 2024-25 (al azar, 20 %). Si alguien pregunta por incendios, decid el 32 %.
- **Incendios = siniestros** (incluye conatos de menos de 1 ha).
- **68 % de causa humana** = 51,4 % negligencias + 16,5 % intencionados (2001-2025).
- **Ejea de los Caballeros:** puesto 268, tipo «Arde aunque el riesgo sea bajo», punto ciego.
- La cifra de **1,18 millones de polígonos** viene del README; no se puede comprobar con los CSV.
