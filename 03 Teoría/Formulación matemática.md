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

## Puntos por partido (ESPN por defecto)
$$p_i = \mathbb{E}[\text{PTS} + \text{3PM} - \text{FGA} + 2\text{FGM} - \text{FTA} + \text{FTM} + \text{REB} + 2\text{AST} + 4\text{STL} + 4\text{BLK} - 2\text{TOV}]$$

## Alineación diaria óptima
$$L(R,d) = \max_{x} \sum_{i \in R}\sum_{s \in E_i} p_i\,\delta_{i,d}\,x_{i,s}\quad \text{s.a.}\ \sum_{s} x_{i,s} \le 1,\ \sum_{i} x_{i,s} \le 1,\ x \in \{0,1\}$$
Es un problema de **asignación** (húngaro / `linear_sum_assignment`). Slots vacíos → mejor agente libre elegible.

$$L(R,w) = \sum_{d \in \mathcal{D}_w} L(R,d), \qquad S(R) = \sum_{w \ge w_c} L(R,w)$$

## Intercambio y ganancias
$T'_a = (T_a \setminus P_a) \cup P_b$, $T'_B = (T_B \setminus P_b) \cup P_a$, seguido de **reparación de roster** (soltar al peor si se excede $R$; pedir agente libre si sobra lugar).

- $g_a = S(T'_a) - S(T_a)$, $l_{a,w} = L(T'_a,w) - L(T_a,w)$
- $g_a^w = \sum_{w \in W_p} \alpha_p\, l_{a,w} + \sum_{w \notin W_p} \alpha_n\, l_{a,w}$, con $\alpha_n = \dfrac{n_p + n_n - \alpha_p n_p}{n_n}$ (igual que el artículo)
- $\hat g_b$: ganancia **percibida** por el rival → [[Modelo de sesgos del rival]]

## Problema
$$\max_{(B,P_a,P_b)}\ \big(f_1, f_2\big) = \big(g_a^w,\ \hat g_b\big)\quad \text{s.a.}\ 1 \le |P_a|,|P_b| \le m,\ g_a > 0,\ \hat g_b > 0$$

## Espacio de búsqueda
$$|\Omega| = (K-1)\left(\sum_{j=1}^{m}\binom{R}{j}\right)^2$$

| Instancia | $K$ | $R$ | $m$ | $|\Omega|$ |
|---|---|---|---|---|
| Pequeña | 4 | 8 | 1 | 192 |
| Pequeña | 4 | 8 | 2 | 3,888 |
| Realista | 10 | 13 | 3 | 1,279,161 |
| Realista | 12 | 13 | 3 | **1,563,419** |
| Solo 1×1 (línea base) | 12 | 13 | 1 | 1,859 |

Cadenas de 3 equipos: _por derivar_ (cada equipo entrega a uno y recibe de otro; crece aprox. con el cubo de $\sum\binom{R}{j}$ por pares de rivales).

## Ligas de categorías (si [[ADR-003 Formato de liga]] lo decide)
Reemplazar $p_i$ por un vector por categoría y $L$ por **suma de z-scores** o **categorías ganadas esperadas** contra el rival de cada semana. FG% y FT% se agregan ponderando por intentos.
