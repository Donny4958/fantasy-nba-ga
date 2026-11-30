---
tags: [decision]
estado: aceptada
fecha: 2026-11-04
decidieron: Paul Cruz Gomez, Luis Andres Mendivil Aguilera
---
# ADR-003 — Formato de la liga

## Contexto
La función objetivo depende del formato. Había que fijarlo para cerrar la [[Ficha ICC390]].

## Decisión
| Aspecto                  | Valor                                                                                                                                                                                                     |
| ------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Liga                     | **Simulada** (no hay liga real; no se proponen tratos a humanos)                                                                                                                                          |
| Plataforma de referencia | **Sleeper**; los cambios se aplican **a mano**                                                                                                                                                            |
| Puntuación               | **Puntos H2H**                                                                                                                                                                                            |
| Equipos                  | **12**                                                                                                                                                                                                    |
| Roster                   | 13 (supuesto; Sleeper lo hace configurable)                                                                                                                                                               |
| Pesos de puntuación      | **Parámetro $\mathbf{w}$ de la instancia**. Sleeper marca como default: puntos, rebote, asistencia, robo, tapón, pérdida, doble-doble, triple-doble, falta técnica y triples, pero no publica los valores |

## Consecuencias
- (+) Objetivo escalar por jugador, igual que el artículo.
- (+) Sin humanos: no hay riesgos de veto ni éticos en esta fase.
- (−) El modelo de sesgos **no se puede calibrar** con aceptaciones reales; los parámetros $\theta$ serán supuestos + análisis de sensibilidad.
- Validación y generación de rosters: **fuera de alcance** mientras estemos en la fase de definición ([[ADR-006 Alcance fase teórica]]).

## Historial
- 2026-11-04: pendiente → aceptada (sesión de preguntas).
