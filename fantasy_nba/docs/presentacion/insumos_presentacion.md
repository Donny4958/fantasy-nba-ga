# Insumos para la presentación final (ICC390)

Para la sesión que arme la presentación. Todo está en el repositorio `fantasy-nba-ga` (bóveda en `Documents\GitP\Evolutivo`). Los textos de la ficha final y de la propuesta también están en el proyecto de Claude ("Computo Evolutivo"): `ficha_final.md` y `propuesta_presentacion.md`.

**Lo da el equipo:** las instrucciones del profesor para la presentación final (duración, láminas, criterios, fecha) y quién expone cada parte.

## Archivos

| Qué | Dónde (en el repositorio) |
|---|---|
| Plantilla del curso (16:9) | `assets/Plantilla_propuesta_ICC390.pptx` |
| Presentación de la propuesta (14 láminas, misma plantilla) | `Entregables/ICC390_propuesta_Cruz_Mendivil.pptx` (y `.pdf`) |
| Ficha final entregada | `Entregables/ICC390_ficha_Cruz_Mendivil.pdf` (fuente: `ICC390_ficha_fuente.html`) |
| Instrucciones de la **propuesta** (como referencia de estilo del profesor) | `assets/instrucciones_propuesta_ICC390.txt` |
| Figuras para láminas (16:9, letra grande) | `fantasy_nba/docs/presentacion/p1…p5_*.png` |
| Figuras de detalle (5 ligas) | `fantasy_nba/docs/analisis/fig1…fig4_*.png` |
| Resultados y análisis | `fantasy_nba/docs/resultados_experimento_3.md`, `fantasy_nba/docs/analisis_resultados.md` |
| Decisiones de implementación | `fantasy_nba/docs/decisiones_implementacion.md` |
| Cifras exactas | `fantasy_nba/docs/analisis/numeros.json`, `tabla_hipervolumen.csv` |
| Tratos con nombres de jugadores | `fantasy_nba/docs/analisis/tratos_decodificados.csv` |

## Figuras para láminas (`fantasy_nba/docs/presentacion/`)

| Archivo | Mensaje |
|---|---|
| `p1_hipervolumen_por_metodo.png` | NSGA-II duplica al aleatorio en las 5 ligas; la tabla de valor y el GA del artículo casi no puntúan |
| `p2_convergencia_liga1.png` | NSGA-II iguala en 1,750 evaluaciones lo que el aleatorio logra con 50,000 (unas 30 veces más eficiente) |
| `p3_frente_liga1.png` | Frente de Pareto de la liga 1 con los 3 casos de estudio marcados («robo», equilibrado, muy atractivo para el rival) |
| `p4_patrones_sesgos.png` | El algoritmo aprende a usar los sesgos del rival (fama 99 %, titulares 93 %, racha 82 %, rivales de los 4 últimos 69 % contra 33 % por azar) |
| `p5_sensibilidad.png` | Robustez: sin sesgo de fama solo sirve el 2 % de las soluciones, sin urgencia el 30 % |

Se regeneran con `python figuras_presentacion.py resultados/20261129_021021_ficha` (después de `analisis.py`).

## Qué prometimos en la propuesta y qué pasó

| Lámina de la propuesta | Promesa | Resultado |
|---|---|---|
| 12 · Criterio de éxito 1 | Mediana del hipervolumen mayor que la tabla de valor y que el GA de Parshall con 50,000 evaluaciones | **Cumplido** en las 5 ligas: A12 = 1.00, p ≤ 1.5 × 10⁻¹¹ |
| 12 · Criterio de éxito 2 | En 24 de 30 corridas, un conjunto con f₂ > 0 y f₁ mayor que el mejor de la tabla | **Cumplido en 30 de 30 corridas en cada liga (150 de 150).** El peor f₁ de NSGA-II (943) supera por mucho al mejor de la tabla (16 a 49) |
| 12 · Plan | Población 100, 500 generaciones, 50,000 evaluaciones, 30 corridas | 50,000 evaluaciones y 30 corridas por liga, en 5 ligas. **Población 60** (mejor en el ajuste previo); alcanza unas 830 generaciones |
| 12 · Barrido | λ ∈ {1,2,3}, p_c ∈ {0.7,0.9}, población ∈ {50,100,200} | λ ∈ {0,1,2,3} en la sensibilidad (sin efecto). p_c y población se barrieron en el experimento 2 con el modelo anterior: población {30,60,100}, p_c {0.7,0.9}. **No se repitió con el modelo final** |
| 9 · Representación | 2 genes × 28 posiciones (activo, rival, 13 + 13 bits) | Misma información en **enteros**: 2 × (rival, 3 nuestros, 3 del rival) = 14 genes. Garantiza como máximo 3 por lado sin reparar tanto |
| 10 · Cruce | Uniforme por gen (cada trato de un padre) | Corte entre tratos: con 2 genes es equivalente. No se implementó el "uniforme de bits con el mismo rival" porque los rivales son distintos (ADR-008) |
| 10 · Mutación | Bit-flip, cambio de rival, prender o apagar un gen, con probabilidad 1/L | 6 operadores con el mismo sentido (cambiar, agregar o quitar un jugador de cada lado, cambiar de rival, activar o desactivar un trato), p = 0.2 por hijo |
| 10 · Reemplazo | (μ + λ) elitista | Igual |
| 11 · Líneas base | Azar, tabla de valor, GA de Parshall | Las tres, con el mismo presupuesto |
| 13 · Riesgos | Perder diversidad en un solo rival; evaluación cara | Frentes de 36 soluciones por corrida con varios rivales. La evaluación tarda unos 13 ms; se usó caché y 15 núcleos. La primera corrida se cayó por memoria y se corrigió |
| 13 · Pregunta abierta | ¿Basta la sensibilidad para validar θ? | La sensibilidad muestra que **no basta**: la validez depende mucho de fama y urgencia. Hace falta calibrar con humanos |

## Cifras clave (experimento 3, según la ficha)

- **Diseño:** 5 ligas × 30 semillas × 50,000 evaluaciones, 4 métodos, 455 corridas, más 95 de sensibilidad. Unas 5.5 h con 15 núcleos.
- **Hipervolumen medio (todas las ligas):** NSGA-II 595,959 · aleatorio 267,112 · GA del artículo 3,544 · tabla de valor 1,412.
- **Por liga:** razón NSGA-II / aleatorio de 2.0 a 2.6; A12 = 1.00 contra cada línea base.
- **Eficiencia:** NSGA-II llega al nivel final del aleatorio con 1,500 a 2,000 evaluaciones (25 a 33 veces menos).
- **Frente:** 36 soluciones por corrida (el aleatorio 9). Al juntar las semillas, de 43 a 62 por liga. El 73 % de las soluciones usan 2 tratos y el tamaño preferido es dar 3 y recibir 2.
- **Cualitativo:**
  - Damos más fama de la que recibimos en el 98.7 % de los tratos.
  - Vendemos jugadores en racha en el 82 %.
  - El 69 % de los tratos va a rivales de los 4 últimos (33 % por azar).
  - Solo en el 46 % recibimos más puntos totales: la ganancia sale del acomodo en la alineación diaria.
- **Caso «robo» (liga 1, f₁ = 2,264):**
  - Al equipo 9 le damos a P.J. Washington, Josh Hart y Jamal Shead, y recibimos a tres novatos (Darius Acuff Jr., Yaxel Lendeborg y Meleek Thomas).
  - Al equipo 11 le damos a James Harden, Toumani Camara y Klay Thompson, y recibimos a Bam Adebayo, Damian Lillard y Tyrese Haliburton.
- **Sensibilidad (robustez del frente base):**
  - Fama a = 0 → 1.8 %; urgencia ρ = 0 → 29.9 %; dotación κ = 1 → 41.8 %.
  - Recencia, cantidad y λ casi sin efecto.

## Limitaciones que conviene decir

1. θ no está calibrado: los tratos son buenos si los rivales tienen esos sesgos, y la sensibilidad muestra que dependen sobre todo de la fama y la urgencia.
2. Los novatos tienen fama 0 (no jugaron en 2025-26), lo que exagera el efecto de la fama.
3. λ no influye con rivales distintos: P casi siempre vale 0.
4. Los tratos son engañosos por diseño (como el sesgo a playoffs del artículo); hay una lectura ética.
5. Liga simulada: proyecciones propias (promedios de nba_api), posiciones aproximadas a partir de G/F/C y una temporada 2026-27 en curso.

## Historia sugerida (para adaptar a las instrucciones)

1. **Problema y recordatorio de la propuesta:** qué intercambios proponer y que el rival diga que sí.
2. **Qué construimos:** datos reales, motor diario con sesgos, NSGA-II, 3 líneas base y la app para verificar a mano.
3. **Diseño experimental:** 5 ligas, 30 semillas, 50,000 evaluaciones, hipervolumen, Mann-Whitney y A12.
4. **Resultado 1:** NSGA-II gana a todas (p1) y es unas 30 veces más eficiente (p2).
5. **Resultado 2:** el frente da opciones de negociación, con un caso con nombres (p3).
6. **Resultado 3:** qué aprendió el algoritmo, que es aprovechar los sesgos (p4).
7. **Resultado 4:** qué tan frágil es eso (p5).
8. **Promesas de la propuesta contra lo que pasó** (tabla de arriba).
9. **Limitaciones y trabajo futuro:** calibrar θ, fama de los novatos, λ.
10. **Conclusión.**
