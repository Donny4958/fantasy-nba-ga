# Resultados · Experimento 2 (ajuste de parámetros + experimento final)

**Fecha:** 2026-11-28 · **Duración:** 19:10 a 19:43 (15 núcleos en paralelo) · **Datos:** liga simulada real (nba_api, temporada 2026-27)
**Carpetas:** `resultados/barrido/` (fase 1) y `resultados/20261128_194320_final/` (fase 2)


> **Aviso (agregado el 2026-11-28):** este experimento **no sigue la ficha final** entregada
> (`Entregables/ICC390_ficha_fuente.html`, ADR-008 del 2026-11-11). Se programó con la versión
> anterior de las decisiones. Sus resultados sirven como prueba del programa, no como resultado final.

## Diferencias con la ficha final

| Ficha final / ADR-008 | Lo que se corrió en este experimento |
|---|---|
| 1 o 2 tratos, con rivales distintos | Hasta 3 tratos; se permitía repetir rival |
| f₁ = G₁ + G₂ − 2·P (un solo caso de riesgo: aceptan los dos) | f₁ con las 4 combinaciones de riesgo de 3 tratos |
| Alineación por día: S = Σ días L(R,d), mejor agente libre por posición y día | Alineación por semana, mejor agente libre por semana |
| ĝ_b con sesgos θ (recencia 15 días, urgencia por lugar en la tabla, fama, dotación, cantidad) | ĝ_b = g_b, sin sesgos (rival racional) |
| Las bajas no pueden ser jugadores de otro trato | No se revisaba |
| Restricciones estrictas: G₁ > 0, G₂ > 0, f₂ > 0 | Se aceptaba ≥ 0 |
| Tres líneas base: aleatorio, voraz con tabla de valor de intercambio, GA del artículo | Solo búsqueda aleatoria |
| 5 ligas simuladas con semillas distintas | Una sola liga |
| 50,000 evaluaciones por corrida, 30 corridas | 3,000 (fase 1) y 10,000 (fase 2) evaluaciones; 10 y 30 semillas |
| Análisis de sensibilidad de θ y λ | No se hizo; se variaron α_p y w_c |

Lo que sí coincide con la ficha: puntuación ESPN, roster de 13 con los 10 puestos titulares,
calendario (w_c = 3, playoffs 23 a 25), α_p = 1.2, λ = 2, hasta 3 jugadores por lado con reparación
a 13, NSGA-II con dominancia de Deb y hipervolumen con referencia (0, 0).

## Fase 1 · Ajuste de parámetros del algoritmo

Configuración del problema `base` (α_p = 1.2, λ = 2, w_c = 3). 54 combinaciones × 10 semillas = 540 corridas, todas con el mismo presupuesto de 3,000 evaluaciones distintas.

| Parámetro | Valores probados |
|---|---|
| N (población) | 30, 60, 100 |
| p_cruza | 0.7, 0.9 |
| p_mutación | 0.2, 0.4, 0.6 |
| p_equilibrado (tratos nuevos armados con valor parecido) | 0.0, 0.5, 0.9 |

### Mejores 5 combinaciones (hipervolumen medio, 10 semillas)

| # | N | p_c | p_m | p_eq | HV medio ± desv. |
|---|---|---|---|---|---|
| 28 | 60 | 0.9 | 0.2 | 0.0 | 18,097.9 ± 3,355.5 |
| 1 | 30 | 0.7 | 0.2 | 0.0 | 18,059.4 ± 3,445.7 |
| 15 | 30 | 0.9 | 0.4 | 0.9 | 18,005.0 ± 2,874.8 |
| 13 | 30 | 0.9 | 0.4 | 0.0 | 17,529.5 ± 3,690.5 |
| 16 | 30 | 0.9 | 0.6 | 0.0 | 17,514.7 ± 2,571.8 |

### Efecto promedio de cada parámetro (HV medio de todas las combinaciones con ese valor)

| Parámetro | Valores → HV medio |
|---|---|
| N | 30 → 16,715 · 60 → 15,973 · 100 → 15,231 |
| p_cruza | 0.7 → 15,779 · 0.9 → 16,167 |
| p_mutación | 0.2 → 16,316 · 0.4 → 16,055 · 0.6 → 15,547 |
| p_equilibrado | 0.0 → 16,280 · 0.5 → 15,639 · 0.9 → 16,001 |

Lectura: con presupuesto fijo conviene una población chica o media (más generaciones), cruza alta y mutación baja. Las diferencias entre las mejores combinaciones son menores que su desviación estándar, así que el algoritmo es poco sensible a sus parámetros. Con 3,000 evaluaciones todas las combinaciones llegan a ~100 % de factibles, por eso los tratos equilibrados ya no marcan diferencia una vez que el algoritmo está ajustado (sí la marcaron en el experimento 1, con menos evaluaciones).

**Elegida para la fase 2:** N = 60, p_c = 0.9, p_m = 0.2, p_eq = 0.0.

## Fase 2 · Experimento final

5 configuraciones del problema × 30 semillas × 2 algoritmos = 300 corridas. Presupuesto: 10,000 evaluaciones distintas por corrida. Línea base: búsqueda aleatoria con el mismo presupuesto.

### Hipervolumen final (media ± desv., 30 semillas)

| Config | α_p | w_c | NSGA-II | Aleatorio | Mejora | p (Mann-Whitney) |
|---|---|---|---|---|---|---|
| base | 1.2 | 3 | 24,352.9 ± 3,404.0 | 7,954.1 ± 1,874.8 | 3.1× | < 10⁻⁶ |
| playoff_alto | 1.5 | 3 | 29,361.5 ± 3,471.1 | 8,748.1 ± 2,329.5 | 3.4× | < 10⁻⁶ |
| sin_playoff | 1.0 | 3 | 22,500.2 ± 3,366.7 | 7,903.5 ± 1,801.3 | 2.8× | < 10⁻⁶ |
| mitad_temporada | 1.2 | 12 | 10,641.4 ± 1,715.7 | 3,530.9 ± 854.3 | 3.0× | < 10⁻⁶ |
| cierre_temporada | 1.2 | 18 | 4,524.8 ± 574.2 | 1,659.4 ± 285.9 | 2.7× | < 10⁻⁶ |

### Otras medidas (promedio por corrida)

| Config | % factibles NSGA-II | % factibles aleatorio | Frente NSGA-II | Frente aleatorio | Mejor f₁ NSGA-II / aleatorio | Segundos NSGA-II / aleatorio |
|---|---|---|---|---|---|---|
| base | 100.0 | 34.1 | 15.8 | 4.6 | 469.2 / 191.8 | 61 / 127 |
| playoff_alto | 100.0 | 35.0 | 16.5 | 4.5 | 570.7 / 221.4 | 62 / 128 |
| sin_playoff | 100.0 | 35.3 | 15.2 | 4.4 | 432.0 / 182.8 | 61 / 128 |
| mitad_temporada | 100.0 | 37.4 | 17.0 | 4.5 | 246.5 / 128.8 | 44 / 82 |
| cierre_temporada | 100.0 | 63.3 | 21.8 | 5.7 | 194.9 / 75.5 | 30 / 51 |

NSGA-II hizo en promedio ~700 generaciones por corrida.

### Ejemplos del frente (configuración base, no dominados entre las 30 semillas; 29 soluciones)

Formato `B; Pa; Pb` (rival; nuestros jugadores que damos; jugadores del rival que recibimos).

| f₁ | f₂ | Tratos |
|---|---|---|
| 469.2 | 6.7 | 11; 3,13; 4,9 · 11; 5,10; 3,13 · 11; 6,12; 6,10 |
| 269.4 | 61.9 | 7; 3; 4 · 11; 4,11,13; 6,7,9 · 11; 5,6,10; 3,8,11 |
| 136.2 | 120.1 | 7; 3,13; 3,10 · 11; 5,6,10; 3,8,11 |
| 20.6 | 199.5 | 11; 3,6,10; 4,6,11 |

## Observaciones para el reporte

- NSGA-II supera a la búsqueda aleatoria en las 5 configuraciones con p < 10⁻⁶ (30 semillas). Su hipervolumen es de 2.7 a 3.4 veces mayor.
- NSGA-II termina con 100 % de la población factible en todas las configuraciones; la aleatoria entre 34 y 63 %.
- El frente de NSGA-II tiene de 15 a 22 soluciones distintas por corrida contra 4 a 6 de la aleatoria: da más opciones de negociación.
- NSGA-II es además unas 2 veces más rápido por corrida con el mismo número de evaluaciones.
- Más peso a playoffs (α_p = 1.5) da el frente más amplio; empezar más tarde (w_c = 12, 18) lo reduce porque quedan menos semanas por ganar.
- En las soluciones de mayor f₁ el algoritmo usa los 3 tratos, varias veces con el mismo rival (equipo 11); las de mayor f₂ son un solo trato.
- El algoritmo es poco sensible a sus parámetros (fase 1): las mejores combinaciones difieren menos que su desviación estándar.
- Pendiente: ĝ_b todavía es igual a g_b (sin sesgos); λ no influye porque los tratos factibles casi nunca se estorban (experimento 1).
