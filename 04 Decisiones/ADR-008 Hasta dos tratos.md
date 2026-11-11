---
tags: [decision]
estado: aceptada
fecha: 2026-11-11
decidieron: Paul Cruz Gomez, Luis Andres Mendivil Aguilera
---
# ADR-008 · Pasar de hasta 3 tratos a hasta 2

## Contexto
Con hasta 3 tratos el castigo por riesgo tenía 4 combinaciones y era difícil de explicar. Se consideró bajar a un solo trato, pero con uno solo hay 1,563,419 soluciones, enumerables en una tarde, y la comprobación 1 de la casilla 8 fallaba.

## Decisión
Cada respuesta tiene **1 o 2 tratos**.

- f1 = g(τ1) + g(τ2) − 2 · max(0, −G(τ1 y τ2)). El riesgo es un solo caso: aceptan los dos juntos y quedo peor.
- f2 = min(ĝ(τ1), ĝ(τ2)).
- Espacio realista: 590,845,094,411 ≈ 5.9 × 10¹¹ (a 1 ms por evaluación, unos 19 años).
- Representación: 2 genes × 28 posiciones = 56.

Reemplaza la parte de "k = 3" de [[ADR-005 Conjunto de intercambios]].
