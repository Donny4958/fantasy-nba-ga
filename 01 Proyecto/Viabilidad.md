---
tags: [proyecto, viabilidad]
estado: revisión
fecha: 2026-11-04
---
# ¿Es posible? — Análisis de viabilidad

> **Actualización 2026-11-04:** la liga será **simulada** (estilo Sleeper, puntos, 12 equipos). Las secciones 1 (fuentes de ESPN) y 4 (ligas reales) quedan como referencia: no hay prueba con humanos ([[ADR-003 Formato de liga]]). La solución ahora es un **conjunto** de tratos, con un espacio de ≈ 6.4 × 10¹⁶; esto cambia la sección 2 ([[ADR-005 Conjunto de intercambios]]).

**Veredicto: SÍ es viable**, siempre que se fije el formato de liga pronto ([[ADR-003 Formato de liga]]) y se acepte que la prueba en ligas reales será **exploratoria** (pocas observaciones), no estadísticamente concluyente.

## 1. Datos — ✅ viable
| Necesidad | Fuente | Estado |
|---|---|---|
| Rosters de todos los equipos de la liga | `espn-api` (`from espn_api.basketball import League`) o Yahoo Fantasy API | ✅ la librería soporta basketball |
| Proyección por jugador | `espn-api` expone puntos totales, promedio y proyectados por jugador | ✅ (proyección de temporada, **no por semana**) |
| Proyección por semana/día | **Construirla**: promedio por partido × partidos programados ese día/semana | ⚠️ trabajo propio, sencillo |
| Calendario NBA | `nba_api` o PDF oficial de la NBA | ✅ |
| Datos que "ve" el rival (últimos 7/15/30 días, ranking) | ESPN / `nba_api` | ✅ |

> Ligas privadas de ESPN requieren las cookies `espn_s2` y `SWID` del usuario. API **no oficial**: puede cambiar → cachear todo en archivos.

## 2. Cómputo — ✅ viable (y esto obliga a justificar bien el evolutivo)
- Espacio realista (12 equipos, roster 13, hasta 3×3): **1,563,419** intercambios → [[Formulación matemática#Espacio de búsqueda|Formulación]].
- Evaluar = resolver asignaciones jugador→slot por día restante (~145 días × 2 equipos). Cada asignación es diminuta (≤13×10).
- **Estimación a medir**: unos pocos ms por intercambio ⇒ la enumeración exhaustiva 2-equipos podría tomar del orden de 1 hora.
- **Consecuencia**: para el caso simple el problema **sí tiene método exacto práctico**. Lo usamos como **oráculo** para medir qué tan cerca queda el GA. El evolutivo se justifica en las versiones que **no** son enumerables: multiobjetivo (frente de Pareto), sesgos calibrados, incertidumbre Monte Carlo y cadenas de 3 equipos.

## 3. Tiempo — ✅ viable
- Temporada hasta el 11 abr 2027; hoy ~semana 3 de fantasy.
- Ventana real para proponer intercambios hasta el *trade deadline* de la liga de fantasy (por definir).

## 4. Validación en ligas reales — ⚠️ viable con límites
- Cada propuesta aceptada/rechazada es **una** observación → en un semestre quizá 10–40. Sirve para calibrar y para una discusión cualitativa, no para pruebas de hipótesis fuertes.
- Complemento cuantitativo: **backtest** con la temporada 2025-26 (proyección vs. puntos reales).

## 5. Riesgos
| Riesgo                                          | Prob.      | Mitigación                                                               |
| ----------------------------------------------- | ---------- | ------------------------------------------------------------------------ |
| Liga de categorías complica la función objetivo | Media      | Empezar con liga de **puntos** (ESPN default)                            |
| API de ESPN cambia o bloquea                    | Baja-media | Caché local; Yahoo como respaldo                                         |
| Ligas con veto / reglas anti-colusión           | Media      | Leer reglas; proponer solo tratos defendibles; no coludir entre nosotros |
| Pocas observaciones reales                      | Alta       | Backtest + simulación de rivales sintéticos                              |
| Profesor: "¿por qué no exhaustivo?"             | Alta       | Ya respondido arriba (oráculo + extensiones)                             |
|                                                 |            |                                                                          |

## 6. Consideración ética (breve)
Explotar sesgos en un juego entre amigos es parte normal del "trading" de fantasy, pero conviene declararlo en el reporte y no usar información privada de otros managers.

Relacionado: [[Ficha ICC390]] · [[Pendientes]]
