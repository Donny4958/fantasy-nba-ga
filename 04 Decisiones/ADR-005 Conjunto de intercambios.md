---
tags: [decision]
estado: aceptada
fecha: 2026-11-04
decidieron: (nombre 1), (nombre 2)
---
# ADR-005 — La solución es un conjunto de intercambios

## Contexto
El artículo busca **un** trato. Queremos proponer varios a la vez.

## Decisiones
| Pregunta | Opción elegida | Alternativas descartadas |
|---|---|---|
| Forma de la solución | **Conjunto** de tratos | un trato; cadena de 3 equipos |
| Máximo de tratos | **k = 3** | k = 2; uno por rival |
| Jugadores por lado | **m = 3**, desiguales permitidos con bajas | solo iguales; m = 2 |
| Disjuntez | **Solo jugadores disjuntos** (dos tratos pueden ir al mismo rival) | un trato por rival; reciclar jugadores |
| Mismo rival dos veces | **(b) negociaciones separadas**: el rival evalúa cada trato por su cuenta | (a) fusionarlos en uno |
| $f_1$ (mi ganancia) | **Suma** de las ganancias de cada trato evaluado solo | todos aceptan juntos; peor caso; esperada |
| $f_2$ (rival) | **Mínimo** de la ganancia percibida entre tratos | suma; aceptación esperada |

## Consecuencias
- (+) Evaluación simple: cada trato se evalúa una vez y se puede **cachear**.
- (+) Con "suma" y negociaciones separadas el **orden/tiempo** de los tratos no cambia $f_1$, así que no hace falta modelar el tiempo explícitamente.
- (−) **Ignora interacciones** entre tratos. Ejemplo: el trato 1 me quita a mi único pívot y el trato 2 me trae otro; la suma los cuenta por separado aunque juntos (o si solo se acepta uno) el resultado sea distinto. Lo declaramos como supuesto.
- (−) **Riesgo para la sección 8 de la ficha:** como $f_1$ y $f_2$ se descomponen por trato, existe un método casi exacto: evaluar los 1,563,419 tratos individuales y luego resolver un **empaquetamiento** (set packing) de ≤3 tratos disjuntos. El empaquetamiento general es NP-difícil, pero con k = 3 y poda podría ser práctico. Defensa: el evolutivo da el frente de Pareto sin evaluar todo, y es la base para la extensión con interacciones.

## Extensión futura (no en alcance)
$f_1$ con todos los tratos aplicados juntos más la restricción "ningún subconjunto aceptado me deja peor" (2³ = 8 escenarios). Esto rompe la descomposición y fortalece la justificación del evolutivo.
