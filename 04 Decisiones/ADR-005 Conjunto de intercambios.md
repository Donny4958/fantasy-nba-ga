---
tags: [decision]
estado: aceptada
fecha: 2026-11-04
decidieron: Paul Cruz Gomez, Luis Andres Mendivil Aguilera
---
# ADR-005 — La solución es un conjunto de intercambios

## Contexto
El artículo busca **un** trato. Queremos proponer varios a la vez.

## Decisiones
| Pregunta              | Opción elegida                                                            | Alternativas descartadas                             |
| --------------------- | ------------------------------------------------------------------------- | ---------------------------------------------------- |
| Forma de la solución  | **Conjunto** de tratos                                                    | un trato; cadena de 3 equipos                        |
| Máximo de tratos      | **k = 2**                                                                 | k = 3; Demasiados cambios                            |
| Jugadores por lado    | **m = 2**, desiguales permitidos con bajas                                | solo iguales; m = 3                                  |
| Disjuntez             | **Solo jugadores disjuntos** (dos tratos pueden ir al mismo rival)        | un trato por rival; reciclar jugadores               |
| Mismo rival dos veces | **(b) negociaciones separadas**: el rival evalúa cada trato por su cuenta | (a) fusionarlos en uno                               |
| $f_1$ (mi ganancia)   | **Suma de positivos − 2 × riesgos** (ver abajo)                           | suma pura; todos aceptan juntos; peor caso; esperada |
| $f_2$ (rival)         | **Mínimo** de la ganancia percibida entre tratos                          | suma; aceptación esperada                            |

## Definición de $f_1$
$$f_1(\mathcal{X}) = \sum_{j} g_a^w(\tau_j) \;-\; \lambda \sum_{S \subseteq \mathcal{X},\ |S| \ge 2} \max\!\big(0,\ -G_a^w(S)\big),\qquad \lambda = 2$$
- **Positivos:** cada trato evaluado solo sobre mi roster actual (ya se exige $g_a^w(\tau_j) > 0$).
- **Riesgos:** cada combinación de ≥2 tratos aceptados juntos (si los demás rivales rechazan) que me deja **por debajo de mi roster original**. Se castiga el doble de lo que se pierde.
- Con $n = 3$ son 4 combinaciones: 3 pares + el trío. Con $n = 2$, una. Con $n = 1$, ninguna.
- $\lambda = 2$ es un parámetro: más alto = más aversión al riesgo.

## Consecuencias
- (+) Los positivos se cachean por trato; solo las combinaciones requieren evaluación conjunta.
- (+) Castiga los conjuntos **frágiles** (el ejemplo del único pívot) sin volverse tan conservador como el peor caso.
- (+) **Fortalece la sección 8 de la ficha:** el término de riesgo depende de combinaciones, así que el problema ya no se parte en "evaluar tratos + empaquetamiento".
- (−) Una combinación que gana menos que la suma, pero sigue siendo positiva, **no** se castiga. Es intencional: no es un riesgo de quedar peor.
- (−) Se asume que el orden de los tratos no importa: todos se evalúan desde la semana actual $w_c$.

## Historial
- 2026-11-04: $f_1$ = suma pura → cambiado a **suma − 2 × riesgos**, porque la suma pura ignoraba interacciones y hacía el problema descomponible (casi exacto por set packing).
