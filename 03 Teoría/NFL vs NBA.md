---
tags: [teoria]
estado: revisión
---
# NFL vs NBA — qué cambia al adaptar [[Parshall 2025]]

| Aspecto         | NFL (artículo)                              | NBA (nuestro)                                                                                                      | Consecuencia                                                      |
| --------------- | ------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------- |
| Partidos        | 1 por semana                                | 2–5 por semana; ESPN permite cambiar alineación **diario**                                                         | $L(R,w) = \sum_{d \in w} L(R,d)$; el **calendario** pesa          |
| Posiciones      | 1 por jugador                               | Multi-elegibilidad (PG/SG/G, SF/PF/F, C, UTIL)                                                                     | Alineación = **asignación bipartita**, no "el mejor por posición" |
| Roster          | 15–17                                       | ~13 (configurable)                                                                                                 | 1×3 obliga a **soltar** jugadores → modelarlo                     |
| Puntuación      | puntos                                      | **puntos** o **categorías** (9-cat)                                                                                | Categorías ⇒ objetivo vectorial                                   |
| "Trampa Vidal"  | suplente mientras el titular está lesionado | descanso (*load management*), equipos que tanquean y apagan estrellas al final, pocos juegos en semanas de playoff | $\alpha_p$ + partidos programados + riesgo de descanso            |
| Sesgo del rival | difícil de observar                         | **observable**: últimos 7/15/30 días, ranking, ADP                                                                 | El modelo de percepción se puede construir y calibrar             |
| Varianza        | alta, pocos juegos                          | menor por juego, muchos juegos                                                                                     | Proyecciones más estables; recencia más tentadora (*hot hand*)    |

## Implicación clave
En NBA el valor de un jugador en playoffs de fantasy depende de **cuántos partidos juega su equipo en esas semanas** y de **si su equipo seguirá compitiendo**. Eso crea intercambios donde el rival ve un jugador "caliente" hoy y yo veo uno que valdrá menos en marzo (o al revés).

Ver [[Formulación matemática]] · [[Modelo de sesgos del rival]]
