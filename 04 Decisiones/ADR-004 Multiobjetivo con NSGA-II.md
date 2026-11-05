---
tags: [decision]
estado: propuesta
fecha: 2026-11-04
decidieron:
---
# ADR-004 — Usar NSGA-II en vez de la función de costo escalarizada

## Contexto
El artículo ajusta $\alpha, \beta, \gamma$ a mano en 5 corridas. Nuestros objetivos (mi ganancia real vs. ganancia percibida por el rival) están en conflicto.

## Decisión propuesta
Optimizar $(g_a^w, \hat g_b)$ con **NSGA-II** y dominancia con restricciones. Mantener el GA escalarizado del artículo como **línea base**.

## Consecuencias
- (+) Una sola corrida da todo el frente de Pareto.
- (+) Comparación cuantitativa con hipervolumen.
- (−) Hay que explicar el frente al usuario final (elegir un punto).

Ver [[NSGA-II]]
