---
tags: [decision]
estado: pendiente
fecha: 2026-11-04
decidieron:
---
# ADR-003 — Formato de la liga de prueba

## Contexto
La función objetivo depende del formato. Hay que fijarlo antes de cerrar la [[Ficha ICC390]].

## Opciones
| Opción | Pros | Contras |
|---|---|---|
| **A. Puntos H2H (ESPN default)** | Objetivo escalar directo, igual al artículo | Menos común en ligas "serias" |
| B. Categorías H2H 9-cat | Más común; objetivo naturalmente multiobjetivo | FG%/FT% no aditivos; z-scores; más complejo |
| C. Ambos (puntos primero, categorías como extensión) | Alcance escalonado | Más trabajo |

## Datos que necesitamos de la liga real
- [ ] Plataforma (ESPN / Yahoo) y `league_id`
- [ ] Número de equipos
- [ ] Tamaño de roster, slots titulares, IR, límite de C
- [ ] Puntos o categorías (y cuáles)
- [ ] Semanas de playoffs de fantasy
- [ ] Fecha límite de intercambios y si hay veto

## Recomendación
**C**: puntos para la formulación base y la ficha; categorías como extensión.

## Decisión
_(pendiente)_
