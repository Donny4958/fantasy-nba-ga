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
- Los dos tratos van a **rivales distintos** (nadie le manda dos ofertas a la misma persona).
- Espacio realista: 562,379,011,909 ≈ 5.6 × 10¹¹ (a 1 ms por evaluación, unos 18 años).
- Representación: 2 genes × 28 posiciones = 56.

Reemplaza la parte de "k = 3" de [[ADR-005 Conjunto de intercambios]].

## Sesión de preguntas antes de la exposición (2026-11-11)
- Instancia: 5 ligas simuladas con semillas distintas.
- Sesgos θ: "el método no cambia, cambian los datos". Se defienden con análisis de sensibilidad.
- Hipervolumen con punto de referencia (0, 0).
- Tiempo: a ~5 ms por evaluación, 50,000 evaluaciones ≈ 4 min por corrida y 30 corridas ≈ 2 h. Medirlo es lo primero.
- Exposición: Paul expone las láminas 1 a 7 y Luis las 8 a 14.
