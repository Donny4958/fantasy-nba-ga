---
tags: [proyecto, entregable]
estado: revisión
plantilla: "[[assets/ICC390_ficha_en_blanco.pdf]]"
decisiones: "[[ADR-003 Formato de liga]], [[ADR-005 Conjunto de intercambios]]"
---
# ICC390 · Ficha de especificación

**Nombre:** Paul Cruz Gómez, Luis Andrés Mendivil Aguilera
**Problema elegido:** Selección de un conjunto de intercambios de jugadores en Fantasy NBA con sesgo a playoffs y modelo de percepción del rival (basado en [[Parshall 2025]]).

> Supuestos fijados: liga simulada estilo **Sleeper**, **12 equipos**, **puntos H2H**, roster de **13**; hasta **3 tratos** de hasta **3 jugadores por lado**.

---

### 1. El problema
*En una frase, sin jerga. ¿Qué hay que decidir?*

Decidir **qué intercambios proponer** (hasta 3, cada uno con un rival y hasta 3 jugadores por lado) para que mi equipo sume más puntos sobre todo en playoffs, y que cada rival crea que su trato le conviene.

### 2. Entrada · la instancia
*¿Qué datos definen un caso particular?*

- $K = 12$ rosters $T_1,\dots,T_K$ de $R = 13$ jugadores; yo soy $T_a$.
- Elegibilidad de posiciones de cada jugador y slots titulares de la liga.
- Vector de pesos de puntuación $\mathbf{w}$ (PTS, REB, AST, STL, BLK, TOV, 3PM, doble-doble, triple-doble, técnica; categorías por defecto de Sleeper).
- Estadísticas proyectadas por partido de cada jugador ⇒ $p_i = \mathbf{w}^\top \mathbf{s}_i$.
- Calendario NBA (qué días juega cada equipo) hasta el final de la temporada de fantasy; semana actual $w_c$; semanas de playoffs $W_p$.
- Mejor agente libre por posición y día.
- **Percepción de cada rival:** promedios de los últimos 15 días de cada jugador, ranking/ADP, lugar en la tabla y parámetros de sesgo $\theta_B = (r, \rho, \kappa, \eta)$ ([[Modelo de sesgos del rival]]).

### 3. Salida · la solución
*¿Qué forma tiene una respuesta?*

Un **conjunto de hasta 3 tratos**:
$$\mathcal{X} = \{\tau_1, \dots, \tau_n\},\quad 1 \le n \le 3,\qquad \tau_j = (B_j,\ P_a^j,\ P_b^j)$$
- $B_j$ rival del trato $j$ (dos tratos **pueden** tener el mismo rival: son negociaciones separadas).
- $P_a^j \subseteq T_a$, $P_b^j \subseteq T_{B_j}$, $1 \le |P_a^j|, |P_b^j| \le 3$.

Ej.: $\{(B{=}4,\{x\},\{y,z\}),\ (B{=}9,\{u,v\},\{q\})\}$. Los puntos ganados son el **valor**, no la solución.

### 4. Espacio de búsqueda
*¿Cuántas soluciones existen? Fórmula + instancia pequeña y realista.*

Tratos individuales: $N_1 = (K-1)\,s^2$, con $s = \sum_{j=1}^{m}\binom{R}{j}$.
Conjuntos: todas las colecciones de $n \le k$ tratos con **jugadores disjuntos** (los míos entre sí; los de un mismo rival entre sí). Cota simple: $|\Omega| \le \sum_{n=1}^{k}\binom{N_1}{n}$.

| Instancia | $K$ | $R$ | $m$ | $k$ | $|\Omega|$ (exacto, con disjuntez) |
|---|---|---|---|---|---|
| **Pequeña** | 4 | 8 | 1 | 2 | 192 + 15,456 = **15,648** |
| **Realista** | 12 | 13 | 3 | 3 | ≈ **6.4 × 10¹⁶** (63,698,426,461,456,787) |

(Un solo trato, como en el artículo: 1,563,419.)

### 5. Función objetivo
*¿Qué número se optimiza y cómo se calcula?*

Puntaje de un roster: $S(R) = \sum_{d} L(R,d)$, con $L(R,d)$ = mejor asignación de los jugadores que juegan el día $d$ a los slots.
Ganancia de **un** trato, aplicado solo, sobre mi roster actual: $g_a^w(\tau)$ con peso $\alpha_p$ en semanas de playoffs ([[Formulación matemática]]).

Ganancia de un **subconjunto** $S \subseteq \mathcal{X}$ de tratos aplicados juntos: $G_a^w(S)$ (si solo esos rivales aceptan).

**Biobjetivo** (maximizar ambos):
$$f_1(\mathcal{X}) = \underbrace{\sum_{j=1}^{n} g_a^w(\tau_j)}_{\text{positivos}} \;-\; \lambda \underbrace{\sum_{\substack{S \subseteq \mathcal{X},\ |S| \ge 2}} \max\!\big(0,\ -G_a^w(S)\big)}_{\text{riesgos}},\qquad \lambda = 2$$
$$f_2(\mathcal{X}) = \min_{j}\ \hat g_{B_j}(\tau_j)$$
- $f_1$: **suma** de mis ganancias por trato **menos el doble de los riesgos**. Un riesgo es una combinación de tratos aceptados que me deja **peor que antes**, por ejemplo cuando un trato me quita a mi único pívot y el que me traía otro es rechazado.
- $f_2$: el trato **menos atractivo** para su rival, según su valor percibido con sesgos (recencia, urgencia, dotación, anclaje).

### 6. Restricciones
*¿Qué la hace inválida? ¿Se puede violar con penalización?*

| Restricción | Tipo | Manejo |
|---|---|---|
| $1 \le n \le 3$; $1 \le \lvert P_a^j\rvert, \lvert P_b^j\rvert \le 3$ | dura | reparación |
| Mis jugadores disjuntos entre tratos; jugadores de un mismo rival disjuntos entre sus tratos | dura | reparación (quitar el repetido) |
| Roster válido tras cada trato (tamaño 13, posiciones); el que recibe de más **suelta a sus peores** y eso cuenta en su ganancia | dura | reparación |
| Las bajas de un trato no pueden ser jugadores de otro trato del conjunto | dura | reparación |
| $g_a^w(\tau_j) > 0$ para todo $j$ (ningún trato me resta) | blanda | dominancia con restricciones |
| $f_2 > 0$ (cada rival cree que gana) | blanda | dominancia con restricciones |

### 7. Línea base
*El método más tonto que puedan programar, y qué da.*

1. **Aleatorio:** muestrear conjuntos válidos al azar y quedarse con los no dominados.
2. **Voraz:** ordenar los tratos 1×1 por $g_a^w$ y agregar los 3 mejores compatibles con $\hat g > 0$.
3. **GA del artículo:** un solo trato con costo escalar $c = -(\alpha g_a^w + \beta g_b - \gamma\lvert g_a^w - g_b\rvert)$.

Qué da: _por medir en la fase de implementación_ (métrica: hipervolumen del frente y mejor $f_1$ con $f_2 > 0$).

### 8. ¿Conviene un evolutivo?
*¿Hay algoritmo exacto práctico? ¿Cuánto cuesta evaluar? Dos renglones.*

Con ~6 × 10¹⁶ conjuntos no hay enumeración práctica. Además, el castigo por riesgo obliga a evaluar cada **combinación** de tratos junta (hasta 4 evaluaciones conjuntas extra, cada una de ~300 asignaciones diarias), así que el problema no se puede partir trato por trato. Como la salida buscada es un **frente de Pareto** con restricciones de disjuntez, un evolutivo multiobjetivo (NSGA-II) es la opción natural.
