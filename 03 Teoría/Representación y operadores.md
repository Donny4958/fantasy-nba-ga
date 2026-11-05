---
tags: [teoria, operadores, aporte]
estado: borrador
---
# Representación y operadores evolutivos

## Representación
Individuo $= (B, \mathbf{x}_a, \mathbf{x}_b)$
- $B$: entero, índice del rival.
- $\mathbf{x}_a \in \{0,1\}^{|T_a|}$, $\mathbf{x}_b \in \{0,1\}^{|T_B|}$: máscaras de quién se intercambia.
- Factible si $1 \le \|\mathbf{x}\|_1 \le 3$ en ambos lados.

## Comparación con el artículo
| Elemento | [[Parshall 2025]] | Nuestra propuesta |
|---|---|---|
| Selección de padres | ninguna explícita (se muta toda la población) | **torneo binario** (con crowding en NSGA-II) |
| Cruza | "combine trades" / "add from other trade" disfrazadas de mutación | **cruza uniforme de máscaras** entre padres con el mismo $B$ |
| Mutación | 6 operadores con prob. fija | flip de bit, swap (cambiar un jugador por otro del mismo roster), cambio de rival (re-muestrear $\mathbf{x}_b$) |
| Reparación | muestreo al azar si excede | quitar/agregar bits hasta $1 \le k \le 3$; luego reparación de roster |
| Reemplazo | elitismo híbrido + filtro 0.3 + truncamiento | $(\mu+\lambda)$ con ranking de no dominancia (NSGA-II) |
| Diversidad entre rivales | top 2 por rival | conservar como **nicho por rival** (opcional) |

## Cruza uniforme (mismo rival)
Para padres $u, v$ con $B_u = B_v$: cada bit del hijo se toma de $u$ o $v$ con prob. 0.5; si los rivales difieren, se cruza solo $\mathbf{x}_a$ y el hijo hereda el $B$ y $\mathbf{x}_b$ de uno de los padres.

## Experimentos de ablación (fase 3)
1. Artículo original (réplica en NBA).
2. + torneo.
3. + cruza.
4. + NSGA-II.
Métricas: mejor $f_1$ factible, hipervolumen, evaluaciones hasta converger, distancia al óptimo exhaustivo.

Ver [[NSGA-II]]
