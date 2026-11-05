---
tags: [proyecto]
estado: revisión
---
# Contexto del proyecto

**Curso:** ICC390 · Cómputo Evolutivo — proyecto final
**Integrantes:** Paul Cruz Gomez, Luis Andres Mendivil Aguilera
**Artículo base:** [[Parshall 2025]] — arXiv:2511.17535

## Idea en una frase
Dado mi equipo de Fantasy NBA, encontrar un **conjunto de hasta 3 intercambios** (cada uno de hasta 3×3 jugadores) que **me mejoren en las semanas de playoffs de fantasy** y que **cada rival perciba como bueno**, usando un algoritmo evolutivo multiobjetivo.

**Supuestos vigentes:** liga simulada estilo Sleeper, puntos H2H, 12 equipos ([[ADR-003 Formato de liga]], [[ADR-005 Conjunto de intercambios]]). La fase actual es solo de definición ([[ADR-006 Alcance fase teórica]]).

## Qué tomamos del artículo
- Formulación del intercambio $(B, P_a, P_b)$ y evaluación por alineación óptima semanal.
- Sesgo a playoffs $\alpha_p$ para mi ganancia.
- La idea de un GA con operadores específicos de intercambios.

## Qué aportamos
1. **Adaptación a NBA** → ver [[NFL vs NBA]].
2. **Modelo de valor percibido por el rival** → [[Modelo de sesgos del rival]]. (Los autores lo admiten como trabajo futuro: *real-time opponent modeling*.)
3. **Operadores formales** (torneo + cruza de subconjuntos + reparación) → [[Representación y operadores]].
4. **Multiobjetivo real** en lugar de pesos $\alpha,\beta,\gamma$ a mano → [[NSGA-II]].

## Fases
1. **Teoría** (actual): formulación, ficha, decisiones.
2. Implementación y réplica del GA del artículo en NBA.
3. Mejoras + experimentos (ablación, hipervolumen).
4. Prueba en ligas reales + reporte.

## Calendario NBA relevante
- Temporada regular 2026-27: **20 oct 2026 → 11 abr 2027** ([[Fuentes de datos]]).
- Al 4 nov 2026 van ~2 semanas de fantasy → quedan ~20 semanas: hay margen para probar intercambios reales.
- Fecha límite de intercambios y semanas de playoffs **de la liga de fantasy**: dependen de la liga → [[ADR-003 Formato de liga]].
