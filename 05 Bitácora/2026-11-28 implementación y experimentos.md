---
tags: [bitacora]
fecha: 2026-11-28
participantes: Paul Cruz Gomez, Luis Andres Mendivil Aguilera
---
# Bitácora — 2026-11-25 al 2026-11-29 · implementación y experimentos

Código en `fantasy_nba/` (SQL Server + Python + app Flask). Resultados en `fantasy_nba/docs/`.

## Qué se hizo
- **Base de datos** `FantasyNBA` en SQL Server: jugadores, calendario, estadísticas por partido 2025-26 y 2026-27 (nba_api), proyecciones, liga simulada y parámetros (`fantasy_nba/sql/01_crear_bd.sql`, `cargar_datos.py`).
- **Motor de evaluación** según [[Ficha ICC390]] y [[ADR-008 Hasta dos tratos]]: alineación diaria óptima con agente libre por día, f₁ = G1 + G2 − 2·P, f₂ = mín(R1, R2) con los 5 sesgos de [[Modelo de sesgos del rival]], restricciones estrictas (`motor.py`).
- **NSGA-II** con representación entera de 2 × 7 genes, reparación, cruza entre tratos, 6 mutaciones, regla de Deb, crowding y elitismo (`ag.py`).
- **Líneas base** de la casilla 7: aleatoria, voraz con tabla de valor y GA de [[Parshall 2025]] (`lineas_base.py`).
- **App local** (`python app.py`): equipos numerados, calculadora con fórmula → datos → resultado, sorteo paso a paso, guía "Cómo calcular" y resultados.
- **Experimentos:**
  - Exp. 1 y 2 (25 y 28 nov): con una versión anterior (3 tratos, alineación semanal, sin sesgos). **No siguen la ficha**; sirven como prueba del programa. → `docs/resultados_experimento_1.md`, `docs/resultados_experimento_2.md`.
  - **Exp. 3 (28-29 nov): según la ficha.** 5 ligas × 30 semillas × 50,000 evaluaciones, 4 métodos y sensibilidad de θ y λ. → `docs/resultados_experimento_3.md`, `docs/analisis_resultados.md`.
- Las decisiones que la ficha no fijaba quedaron en `docs/decisiones_implementacion.md`: fama, titulares, clasificación para urgencia, bajas y ligas por draft.

## Resultados principales (exp. 3)
- NSGA-II supera a las 3 líneas base en las 5 ligas: A12 = 1.00 y p ≤ 1.5 × 10⁻¹¹. Su hipervolumen es unas 2.2 veces el del aleatorio y llega a su nivel con 25 a 33 veces menos evaluaciones.
- El GA del artículo y la voraz casi no encuentran tratos aceptables bajo el modelo de sesgos.
- **Las soluciones explotan los sesgos**: en el 98.7 % de los tratos damos más fama de la que recibimos, en el 82 % vendemos jugadores en racha, y se apunta a los rivales de los 4 últimos lugares.
- La robustez depende de θ: con fama 0 solo el 1.8 % del frente sigue siendo factible; con urgencia 0, el 29.9 %.
- λ no tiene efecto con rivales distintos.

## Incidentes
- La primera corrida del exp. 3 se cayó por memoria (cachés sin tope, decenas de GB). Se corrigió con un tope ajustado a la memoria libre y 4 GB de reserva, y se reanudó sin perder corridas.

## Decisiones abiertas
- Fama de los novatos: hoy vale 0, lo que exagera el sesgo. ¿Usar la posición en el draft?
- ¿Quitar λ o justificarlo como protección que casi nunca se activa?
- Calibrar θ con datos reales (fase práctica).

## Siguiente sesión
Redactar resultados y discusión del reporte con `docs/analisis_resultados.md` y las figuras de `docs/analisis/`. Ver [[Pendientes]].
