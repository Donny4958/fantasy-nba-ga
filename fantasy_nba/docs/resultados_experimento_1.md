# Resultados · Experimento 1 (NSGA-II vs búsqueda aleatoria)

**Fecha:** 2026-11-28 · **Carpeta:** `resultados/20261128_183727` · **Datos:** liga simulada real (nba_api, temporada 2026-27)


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
| 50,000 evaluaciones por corrida, 30 corridas | Unas 1,000 evaluaciones (80 generaciones, N = 40), 10 semillas |
| Análisis de sensibilidad de θ y λ | No se hizo; se variaron α_p y w_c |

Lo que sí coincide con la ficha: puntuación ESPN, roster de 13 con los 10 puestos titulares,
calendario (w_c = 3, playoffs 23 a 25), α_p = 1.2, λ = 2, hasta 3 jugadores por lado con reparación
a 13, NSGA-II con dominancia de Deb y hipervolumen con referencia (0, 0).

## Configuración

| Parámetro | Valor |
|---|---|
| Población N | 40 |
| Generaciones | 80 |
| p_cruza / p_mutación | 0.9 / 0.3 |
| Tratos equilibrados | 50 % de los tratos nuevos |
| Semillas por configuración | 10 |
| Línea base | búsqueda aleatoria con el mismo número de evaluaciones distintas |
| Métrica | hipervolumen del frente factible, referencia (0, 0) |
| Prueba | Mann-Whitney U unilateral (H1: NSGA-II > aleatorio) |

Escenarios del problema (λ = 2 en todos):

| Config | α_p | w_c |
|---|---|---|
| base | 1.2 | 3 |
| playoff_alto | 1.5 | 3 |
| sin_playoff | 1.0 | 3 |
| mitad_temporada | 1.2 | 12 |
| cierre_temporada | 1.2 | 18 |

## Hipervolumen final (media ± desv., 10 semillas)

| Config | NSGA-II | Aleatorio | p | ¿NSGA-II mejor? |
|---|---|---|---|---|
| base | 9,409.7 ± 5,444.8 | 2,974.1 ± 1,658.6 | 0.00141 | sí |
| playoff_alto | 9,828.6 ± 2,485.3 | 3,648.5 ± 1,522.8 | 0.00012 | sí |
| sin_playoff | 9,525.3 ± 1,713.5 | 3,413.1 ± 2,082.5 | 0.00016 | sí |
| mitad_temporada | 3,759.6 ± 1,193.8 | 1,722.3 ± 1,019.3 | 0.00181 | sí |
| cierre_temporada | 2,282.7 ± 398.2 | 930.8 ± 221.1 | 0.00009 | sí |

## Otras medidas (promedio por corrida)

| Config | % factibles NSGA-II | % factibles aleatorio | Tamaño frente NSGA-II | Tamaño frente aleatorio | Evaluaciones | Segundos NSGA-II |
|---|---|---|---|---|---|---|
| base | 87.8 | 14.5 | 5.8 | 2.3 | 1,034 | 3.5 |
| playoff_alto | 92.8 | 16.5 | 6.9 | 2.3 | 1,077 | 3.6 |
| sin_playoff | 95.8 | 15.2 | 6.2 | 2.5 | 1,054 | 3.4 |
| mitad_temporada | 94.8 | 13.2 | 6.2 | 2.5 | 1,005 | 2.2 |
| cierre_temporada | 100.0 | 23.5 | 8.7 | 3.6 | 1,098 | 1.6 |

## Ejemplos de soluciones (configuración base, no dominadas entre semillas)

Formato: `B; Pa; Pb` (rival; nuestros jugadores que damos; jugadores del rival que recibimos).

| f₁ | f₂ | Tratos |
|---|---|---|
| 245.0 | 15.2 | 7; 4,8; 3,8,10 · 11; 5,11,13; 6,7,10 |
| 115.7 | 95.1 | 11; 10; 11 · 11; 3,11,12; 4,9,10 |
| 37.9 | 135.2 | 11; 10; 11 |
| 18.2 | 180.9 | 7; 3,8,12; 3,8,10 |

Los extremos muestran el compromiso: mucha ganancia para nosotros con un rival apenas convencido, o tratos muy atractivos para el rival con poca ganancia propia. El trato `11; 10; 11` aparece en el frente de casi todas las configuraciones.

## Observaciones

- NSGA-II supera a la búsqueda aleatoria en las 5 configuraciones (p < 0.01 en todas).
- NSGA-II casi siempre termina con toda su población factible; la aleatoria se queda entre 13 y 24 %.
- Con w_c más tardío (mitad y cierre de temporada) quedan menos semanas por ganar y el hipervolumen baja, como se esperaba.
- λ no cambió los resultados en la prueba previa (λ = 0, 2 y 4 dieron lo mismo): los tratos factibles casi nunca se estorban entre sí, así que el término de riesgo casi nunca se activa.
- ĝ_b todavía es igual a g_b (sin sesgos).
- Cada corrida de NSGA-II tarda de 1.5 a 4 segundos.
- Se corrigió después de este experimento: el mismo conjunto de tratos escrito en otro orden contaba como individuos distintos (aparecían duplicados en los frentes de mitad_temporada y playoff_alto).
