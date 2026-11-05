---
tags: [decision]
estado: aceptada
fecha: 2026-11-04
decidieron: Paul Cruz Gomez, Luis Andres Mendivil Aguilera
---
# ADR-007 — Parámetros de la instancia

## Contexto
Faltaban los valores concretos para cerrar la [[Ficha ICC390]]. Criterio acordado: **usar lo mismo que [[Parshall 2025]] cuando exista un equivalente**, y los valores recomendados para lo demás.

## Decisiones
### Puntuación $\mathbf{w}$: la misma fuente que el artículo (ESPN)
El artículo usa las proyecciones y la puntuación de ESPN. Su equivalente en NBA es la puntuación por defecto de ESPN Fantasy Basketball:

| PTS | 3PM | FGM | FGA | FTM | FTA | REB | AST | STL | BLK | TOV |
|---|---|---|---|---|---|---|---|---|---|---|
| +1 | +1 | +2 | −1 | +1 | −1 | +1 | +2 | +4 | +4 | −2 |

Fuente: https://www.espn.com/nba/story/_/id/20800285 ([[Fuentes de datos]]). La liga sigue siendo de referencia Sleeper; Sleeper permite configurar estos pesos.

### Sesgo a playoffs: igual que el artículo
- $\alpha_p = 1.2$ (default del artículo).
- 3 semanas de playoffs, como en el artículo (semanas 15–17 de la NFL).

### Calendario (semanas de lunes a domingo)
- Semana 1 = 19–25 oct 2026; semana actual $w_c = 3$ (2–8 nov).
- Última semana = **25** (5–11 abr 2027; la temporada regular termina el 11 abr).
- $W_p = \{23, 24, 25\}$ (22 mar – 11 abr 2027).
- $n_p = 3$, $n_n = 20$ ⇒ $\alpha_n = (3 + 20 - 1.2\cdot3)/20 = 0.97$.

### Roster y slots titulares
- Roster 13 = **10 titulares + 3 banca**.
- Titulares: PG, SG, **G** (PG/SG), SF, PF, **F** (SF/PF), C, C, UTIL, UTIL.

### Sesgos del rival $\theta$ (supuestos, sin calibrar)
| Parámetro | Valor | Rango de sensibilidad |
|---|---|---|
| $r$ (recencia) | 0.3 | 0 – 1 |
| $\rho$ (urgencia) | 0.05 por semana; **0.15** para los 4 últimos de la tabla | 0 – 0.3 |
| $\kappa$ (dotación) | 0.3 | 0 – 1 |
| $\eta$ (cantidad) | 5 pts por jugador de diferencia | 0 – 15 |
| $a$ (anclaje) | 0.1 | 0 – 0.5 |

### Castigo por riesgo
- $\lambda = 2$, justificado por la **aversión a la pérdida** de la teoría prospectiva: las pérdidas pesan ≈ 2–2.25 veces las ganancias (Tversky & Kahneman 1992, 🔎 verificar).

### Tamaño
- $K = 12$, $R = 13$, $m = 3$, $k = 3$ (sin cambio).

## Consecuencias
- (+) Coherente con el artículo base, lo que facilita comparar.
- (+) Cada valor supuesto tiene un rango para el análisis de sensibilidad.
- (−) La puntuación ESPN castiga los tiros fallados (FGA/FTA), algo que Sleeper no trae por defecto; se declara como supuesto.
- (−) $\theta$ no está calibrado (la liga es simulada).
