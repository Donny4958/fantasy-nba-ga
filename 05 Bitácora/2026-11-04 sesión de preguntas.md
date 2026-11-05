---
tags: [bitacora]
fecha: 2026-11-04
participantes: Paul Cruz Gomez, Luis Andres Mendivil Aguilera
---
# Bitácora — 2026-11-04 · Sesión de preguntas

Ronda de preguntas para cerrar la definición del problema.

## Respuestas
| Tema | Respuesta |
|---|---|
| Liga real | No: **solo simulación** |
| Plataforma | **Sleeper**, cambios manuales |
| Puntuación | **Puntos H2H** |
| Equipos | **12** |
| Alcance | **Solo definir el problema, nada de código** |
| Forma de la solución | **Conjunto** de intercambios, hasta **3** |
| Tamaño de trato | **m = 3**, desiguales con bajas |
| Disjuntez | Solo jugadores; mismo rival permitido como **negociación separada** |
| Objetivo | **Biobjetivo**: $f_1$ = **suma** de mis ganancias; $f_2$ = **mínimo** percibido por los rivales |
| Rival | Ve proyecciones **con sesgos** |

## Decisiones registradas
[[ADR-003 Formato de liga]] · [[ADR-005 Conjunto de intercambios]] · [[ADR-006 Alcance fase teórica]] · [[ADR-007 Parámetros de la instancia]]

## Efectos
- [[Ficha ICC390]] reescrita (secciones 1–8).
- Espacio realista ≈ 6.4 × 10¹⁶.
- Riesgo detectado: la "suma" hace el problema descomponible (ver ADR-005).
- **Resuelto:** $f_1$ = suma de positivos − **2 × riesgos**, donde un riesgo es una combinación de tratos aceptados que me deja peor que antes. Rompe la descomposición.
