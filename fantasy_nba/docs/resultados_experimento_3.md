# Resultados · Experimento 3 (según la ficha final)

**Fecha:** 2026-11-28 20:32 a 2026-11-29 02:10 (15 núcleos; se relanzó una vez a las 21:43 por falta de memoria, sin perder corridas terminadas)
**Carpeta:** `resultados/20261129_021021_ficha` (corridas en `resultados/ficha/`)
**Decisiones no fijadas en la ficha:** `docs/decisiones_implementacion.md`

Este experimento **sí sigue la ficha final** (ICC390, ADR-008): 1 o 2 tratos con rivales distintos, f₁ = G1 + G2 − 2·P, f₂ = mín(R1, R2) con los 5 sesgos del rival, alineación diaria con el mejor agente libre por día, restricciones estrictas (> 0), bajas sin tocar jugadores del otro trato, 5 ligas simuladas, 30 semillas, 50,000 evaluaciones y las 3 líneas base.

## Configuración

| Parámetro | Valor |
|---|---|
| Ligas | 5, simuladas con draft serpiente (semillas 1 a 5), 12 equipos × 13 |
| Datos | 501 jugadores, 175 días; recencia con los 15 días hasta el 2026-11-25 |
| Semana actual / playoffs | w_c = 3; semanas 23 a 25; α_p = 1.2, α_n = 0.97 |
| Sesgos θ | r = 0.3, ρ = 0.05 (0.15 los 4 últimos), κ = 0.3, η = 5, a = 0.1; λ = 2 |
| NSGA-II | N = 60, p_c = 0.9, p_m = 0.2, 50 % de tratos nuevos equilibrados |
| Presupuesto | 50,000 evaluaciones distintas por corrida, igual para todos los métodos |
| Corridas | 5 ligas × 30 semillas × (NSGA-II, aleatorio, GA del artículo) + voraz 1 por liga = 455 |
| Métrica | Hipervolumen de los factibles no dominados, referencia (0, 0); Mann-Whitney unilateral |

## Hipervolumen final (media ± desv., 30 semillas)

| Liga | NSGA-II | Aleatorio | GA del artículo | Voraz (1 corrida) |
|---|---|---|---|---|
| 1 | 742,888 ± 16,538 | 317,924 ± 39,892 | 857 ± 1,218 | 121 |
| 2 | 899,593 ± 16,242 | 448,826 ± 31,274 | 13,859 ± 3,509 | 4,075 |
| 3 | 338,758 ± 22,832 | 145,120 ± 14,191 | 88 ± 163 | 129 |
| 4 | 401,469 ± 14,080 | 194,927 ± 16,890 | 1,463 ± 1,614 | 1,682 |
| 5 | 597,085 ± 19,373 | 228,763 ± 37,143 | 1,455 ± 397 | 1,055 |
| **Todas** | **595,959** | **267,112** | **3,544** | **1,412** |

Valores p (NSGA-II mayor): contra el aleatorio p = 1.5 × 10⁻¹¹ en cada liga y 1.1 × 10⁻³⁴ con las 5 juntas; contra el GA del artículo p ≤ 1.5 × 10⁻¹¹ en cada liga y 4.3 × 10⁻⁵¹ juntas. En las 5 ligas, **la peor corrida de NSGA-II supera a la mejor del aleatorio** (por ejemplo, liga 1: 665,918 contra 416,196).

## Otras medidas (promedio por corrida)

| Método | Soluciones en el frente | Mejor f₁ | Mejor f₂ | Corridas sin ninguna solución factible | Segundos |
|---|---|---|---|---|---|
| NSGA-II | 36.3 | 1,808.8 | 735.6 | 0 de 150 | 659 |
| Aleatorio | 9.0 | 933.4 | 577.2 | 0 de 150 | 665 |
| GA del artículo | 1.8 | 21.1 | 232.8 | 35 de 150 | 495 |
| Voraz | 1.4 | 32.1 | 47.9 | 0 de 5 | 2 |

Del GA del artículo, solo el 21.9 % de su población final es factible con nuestros objetivos. Su costo no considera los sesgos del rival ni el riesgo, y propone un solo trato. De la voraz, menos del 3 % de sus candidatos es factible: los tratos "justos" según la tabla de valor casi no nos dan ganancia.

El 73 % de las soluciones de los frentes de NSGA-II usan los 2 tratos.

## Ejemplos (liga 1, no dominados entre las 30 semillas: 62 soluciones)

Formato `B; Pa; Pb` (rival; nuestros que damos; del rival que recibimos). Se pueden revisar en la calculadora con "Liga simulada 1".

| f₁ | f₂ | Tratos |
|---|---|---|
| 2,264.2 | 10.4 | 9; 9,11,13; 3,4,12 · 11; 3,10,12; 2,6,12 |
| 1,853.6 | 97.9 | 9; 8,10,12; 3,4,12 · 11; 3,9,11; 2,6,12 |
| 1,314.7 | 236.7 | 9; 5,11,13; 3,4,12 · 11; 3,7,10; 1,6 |
| 799.5 | 457.0 | 9; 3,10,13; 3,4,12 · 11; 9,11,12; 6,12 |
| 2.9 | 761.8 | 9; 3,5,12; 3,4,12 |

## Sensibilidad de θ y λ (liga 1, 5 semillas, 10,000 evaluaciones)

Robustez = % de las soluciones del frente con θ base que siguen factibles si el rival tiene esa variante.

| Variante | Soluciones en el frente | Mejor f₁ | Mejor f₂ | Robustez |
|---|---|---|---|---|
| base | 35.8 | 2,076.4 | 757.4 | — |
| r = 0 | 31.4 | 1,790.2 | 647.5 | 88.2 % |
| r = 0.6 | 44.8 | 2,239.5 | 942.8 | 100 % |
| r = 1 | 37.6 | 2,978.8 | 1,549.0 | 100 % |
| ρ = 0 | 19.8 | 855.2 | 742.2 | **29.9 %** |
| ρ = 0.15 | 41.6 | 3,195.0 | 803.4 | 100 % |
| ρ = 0.3 | 47.0 | 4,202.4 | 819.2 | 100 % |
| κ = 0 | 41.2 | 2,644.5 | 892.2 | 100 % |
| κ = 0.6 | 30.2 | 1,550.5 | 619.8 | 76.5 % |
| κ = 1 | 16.8 | 920.6 | 383.4 | **41.8 %** |
| η = 0 | 37.4 | 2,074.8 | 757.4 | 100 % |
| η = 10 | 38.0 | 2,171.3 | 761.8 | 100 % |
| η = 15 | 33.6 | 1,881.8 | 761.8 | 100 % |
| a = 0 | 20.4 | 627.6 | 437.3 | **1.8 %** |
| a = 0.3 | 47.8 | 3,882.1 | 2,308.9 | 100 % |
| a = 0.5 | 41.8 | 4,760.7 | 4,125.4 | 100 % |
| λ = 0 | 34.2 | 2,026.6 | 757.4 | 100 % |
| λ = 1 | 34.8 | 2,074.7 | 757.4 | 100 % |
| λ = 3 | 35.8 | 2,076.4 | 757.4 | 100 % |

## Observaciones

- **NSGA-II supera a las 3 líneas base** en las 5 ligas con significancia muy alta. Su hipervolumen es unas 2.2 veces el del aleatorio, y encuentra 4 veces más opciones de negociación.
- **El GA del artículo y la voraz casi no producen tratos aceptables** bajo nuestro modelo. El GA optimiza un solo trato con un costo que ignora los sesgos del rival. La tabla de valor propone tratos "justos" que casi no nos dejan ganancia. Esto respalda la casilla 8 de la ficha.
- **Las soluciones dependen mucho de los sesgos supuestos (hallazgo importante).**
  - Con **fama = 0**, solo el 1.8 % de las soluciones base sigue siendo factible. El algoritmo aprende a ofrecer jugadores con "nombre" (buena temporada pasada) que hoy valen menos.
  - Con **urgencia = 0**, el 29.9 % sigue factible. El algoritmo también aprovecha que el rival valora más el presente, y nosotros los playoffs.
  - Con **dotación κ = 1**, el 41.8 % sigue factible.
  - Como θ no está calibrado (ADR-007), los tratos concretos se deben presentar como dependientes de esos supuestos. La fase práctica propuesta (calibrar θ con aceptaciones reales) es la forma de validarlos.
- **La recencia (r) y la cantidad (η) apenas cambian la robustez.** El frente es estable ante ellas.
- **λ no tiene efecto** (0, 1, 2 y 3 dan casi el mismo frente). Con rivales distintos, los dos tratos casi nunca se estorban, así que P casi siempre vale 0. Ya se había visto en los experimentos 1 y 2.
- **Rendimiento:** unos 11 minutos por corrida de NSGA-II con 50,000 evaluaciones y 15 núcleos en paralelo. La primera ejecución se cayó por memoria (cachés sin tope); se corrigió con un tope ajustado a la memoria libre y se reanudó sin perder corridas.
