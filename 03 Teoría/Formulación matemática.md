---
tags: [teoria, formulacion]
estado: borrador
---
# Formulación matemática (versión NBA)

## Notación
| Símbolo | Significado |
|---|---|
| $K$ | número de equipos; yo soy $a$ |
| $T_k$ | roster del equipo $k$, $|T_k| = R$ |
| $\mathcal{D}$ | días restantes hasta el final de la temporada de fantasy; $\mathcal{D}_w$ los de la semana $w$ |
| $W_p$ | semanas de playoffs de fantasy |
| $p_i$ | puntos de fantasy proyectados por partido del jugador $i$ |
| $\delta_{i,d} \in \{0,1\}$ | el equipo NBA de $i$ juega el día $d$ (y $i$ no está descartado) |
| $\mathcal{S}$ | slots titulares (PG, SG, SF, PF, C, G, F, UTIL…) |
| $E_i \subseteq \mathcal{S}$ | slots a los que $i$ es elegible |

## Puntos por partido
$p_i = \mathbf{w}^\top \mathbb{E}[\mathbf{s}_i]$, donde $\mathbf{s}_i$ son las estadísticas por partido y $\mathbf{w}$ los pesos de la liga ([[ADR-003 Formato de liga]]).
Categorías default de Sleeper: PTS, REB, AST, STL, BLK, TOV, 3PM, doble-doble, triple-doble, técnica (valores configurables).
Ejemplo de referencia (ESPN): $\text{PTS} + \text{3PM} - \text{FGA} + 2\text{FGM} - \text{FTA} + \text{FTM} + \text{REB} + 2\text{AST} + 4\text{STL} + 4\text{BLK} - 2\text{TOV}$.

## Alineación diaria óptima
$$L(R,d) = \max_{x} \sum_{i \in R}\sum_{s \in E_i} p_i\,\delta_{i,d}\,x_{i,s}\quad \text{s.a.}\ \sum_{s} x_{i,s} \le 1,\ \sum_{i} x_{i,s} \le 1,\ x \in \{0,1\}$$
Es un problema de **asignación** (húngaro / `linear_sum_assignment`). Slots vacíos → mejor agente libre elegible.

$$L(R,w) = \sum_{d \in \mathcal{D}_w} L(R,d), \qquad S(R) = \sum_{w \ge w_c} L(R,w)$$

## Intercambio y ganancias
$T'_a = (T_a \setminus P_a) \cup P_b$, $T'_B = (T_B \setminus P_b) \cup P_a$, seguido de **reparación de roster** (soltar al peor si se excede $R$; pedir agente libre si sobra lugar).

- $g_a = S(T'_a) - S(T_a)$, $l_{a,w} = L(T'_a,w) - L(T_a,w)$
- $g_a^w = \sum_{w \in W_p} \alpha_p\, l_{a,w} + \sum_{w \notin W_p} \alpha_n\, l_{a,w}$, con $\alpha_n = \dfrac{n_p + n_n - \alpha_p n_p}{n_n}$ (igual que el artículo)
- $\hat g_b$: ganancia **percibida** por el rival → [[Modelo de sesgos del rival]]

## Problema (versión vigente: conjunto de tratos, [[ADR-005 Conjunto de intercambios]])
Solución $\mathcal{X} = \{\tau_1,\dots,\tau_n\}$, $1 \le n \le k = 3$, $\tau_j = (B_j, P_a^j, P_b^j)$.

$$f_1(\mathcal{X}) = \sum_{j} g_a^w(\tau_j) - \lambda \sum_{S \subseteq \mathcal{X},\, |S|\ge2} \max\big(0, -G_a^w(S)\big),\quad \lambda = 2$$
$$f_2(\mathcal{X}) = \min_j \hat g_{B_j}(\tau_j)$$
$$\max_{\mathcal{X}}\ \big(f_1, f_2\big)$$
$G_a^w(S)$: ganancia ponderada a playoffs con los tratos de $S$ aplicados juntos ($T_a$ menos todos los $P_a^j$, más todos los $P_b^j$ de $S$, con reparación).
s.a.
- $1 \le |P_a^j|, |P_b^j| \le m = 3$
- $P_a^i \cap P_a^j = \varnothing$ para $i \ne j$; si $B_i = B_j$, también $P_b^i \cap P_b^j = \varnothing$
- roster válido tras cada trato (bajas por reparación, sin tocar jugadores de otros tratos)
- $g_a^w(\tau_j) > 0\ \forall j$, $\ f_2 > 0$

Cada $g_a^w(\tau_j)$ se calcula aplicando **solo** $\tau_j$ a $T_a$. El término de riesgo captura las interacciones entre tratos.

### Versión de un solo trato (artículo)
$$\max_{(B,P_a,P_b)}\ \big(g_a^w,\ \hat g_b\big)\quad \text{s.a.}\ 1 \le |P_a|,|P_b| \le m,\ g_a > 0,\ \hat g_b > 0$$

## Espacio de búsqueda
$$|\Omega| = (K-1)\left(\sum_{j=1}^{m}\binom{R}{j}\right)^2$$

| Instancia | $K$ | $R$ | $m$ | $|\Omega|$ |
|---|---|---|---|---|
| Pequeña | 4 | 8 | 1 | 192 |
| Pequeña | 4 | 8 | 2 | 3,888 |
| Realista | 10 | 13 | 3 | 1,279,161 |
| Realista | 12 | 13 | 3 | **1,563,419** |
| Solo 1×1 (línea base) | 12 | 13 | 1 | 1,859 |

### Conjuntos de hasta $k$ tratos (vigente)
Conteo exacto con disjuntez: se cuentan tuplas ordenadas con mis subconjuntos disjuntos y, para rivales repetidos, sus subconjuntos disjuntos; luego se divide entre $n!$.

| Instancia | $K$ | $R$ | $m$ | $k$ | $n=1$ | $n=2$ | $n=3$ | Total |
|---|---|---|---|---|---|---|---|---|
| Pequeña | 4 | 8 | 1 | 2 | 192 | 15,456 | — | **15,648** |
| Pequeña | 4 | 8 | 1 | 3 | 192 | 15,456 | 680,064 | 695,712 |
| Realista | 12 | 13 | 3 | 3 | 1,563,419 | 5.91 × 10¹¹ | 6.37 × 10¹⁶ | **≈ 6.37 × 10¹⁶** |

Cota sin disjuntez: $\sum_{n\le3}\binom{N_1}{n} \approx 6.37\times10^{17}$ (la disjuntez elimina ~90 %).

Cadenas de 3 equipos: _fuera de alcance_ (cada equipo entrega a uno y recibe de otro; crece aprox. con el cubo de $\sum\binom{R}{j}$ por pares de rivales).

## Ligas de categorías (si [[ADR-003 Formato de liga]] lo decide)
Reemplazar $p_i$ por un vector por categoría y $L$ por **suma de z-scores** o **categorías ganadas esperadas** contra el rival de cada semana. FG% y FT% se agregan ponderando por intentos.
