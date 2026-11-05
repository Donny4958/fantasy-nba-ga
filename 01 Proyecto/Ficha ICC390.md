---
tags: [proyecto, entregable]
estado: borrador
plantilla: "[[assets/ICC390_ficha_en_blanco.pdf]]"
---
# ICC390 · Ficha de especificación

**Nombre:** _(nombre 1)_, _(nombre 2)_
**Problema elegido:** Optimización de intercambios de jugadores en Fantasy NBA con sesgo a playoffs y modelo de percepción del rival (basado en [[Parshall 2025]]).

> Supuesto de trabajo mientras se cierra [[ADR-003 Formato de liga]]: liga ESPN de **12 equipos**, **puntos H2H** con el sistema por defecto, roster de **13** jugadores.

---

### 1. El problema
*En una frase, sin jerga. ¿Qué hay que decidir?*

Decidir **a qué rival** proponerle un cambio y **qué jugadores** (hasta 3 por lado) darle y pedirle, para que mi equipo sume más puntos sobre todo en las semanas de playoffs, y que el rival crea que también sale ganando.

### 2. Entrada · la instancia
*¿Qué datos definen un caso particular?*

- $K$ equipos y sus rosters $T_1,\dots,T_K$ (≈13 jugadores c/u); yo soy $T_a$.
- Elegibilidad de posiciones de cada jugador (PG, SG, SF, PF, C; puede tener varias) y slots titulares de la liga (PG, SG, SF, PF, C, G, F, UTIL…).
- Proyección de puntos por partido $p_i$ de cada jugador y calendario NBA (qué días juega su equipo) desde hoy hasta el final de la temporada de fantasy.
- Semana actual $w_c$ y semanas de playoffs $W_p$.
- Mejores agentes libres disponibles por posición.
- Para el rival: promedios recientes (últimos 15 días), ranking/ADP de cada jugador y lugar en la tabla.

### 3. Salida · la solución
*¿Qué forma tiene una respuesta?*

Una **asignación + dos subconjuntos**: la tupla $(B, P_a, P_b)$ con
- $B \in \{1,\dots,K\}\setminus\{a\}$ el rival,
- $P_a \subseteq T_a$, $P_b \subseteq T_B$, $1 \le |P_a|, |P_b| \le 3$.

Ej.: $(B=7,\ P_a=\{\text{jugador }x\},\ P_b=\{y, z\})$. El número "+18.4 puntos" es el **valor**, no la solución. (Con NSGA-II la salida final es un *conjunto* de tuplas: el frente de Pareto.)

### 4. Espacio de búsqueda
*¿Cuántas soluciones existen? Fórmula + instancia pequeña y realista.*

$$|\Omega| = (K-1)\left(\sum_{j=1}^{m}\binom{R}{j}\right)^2$$

- **Pequeña** ($K=4$, $R=8$, $m=1$): $3 \cdot 8^2 = \mathbf{192}$.
- **Realista** ($K=12$, $R=13$, $m=3$): $\binom{13}{1}+\binom{13}{2}+\binom{13}{3} = 13+78+286 = 377$ ⇒ $11 \cdot 377^2 = \mathbf{1{,}563{,}419}$.

(Con cadenas de 3 equipos crece varios órdenes de magnitud → [[Formulación matemática#Espacio de búsqueda]].)

### 5. Función objetivo
*¿Qué número se optimiza y cómo se calcula?*

Puntos de un jugador por partido (ESPN por defecto):
$f = \text{PTS} + \text{3PM} - \text{FGA} + 2\,\text{FGM} - \text{FTA} + \text{FTM} + \text{REB} + 2\,\text{AST} + 4\,\text{STL} + 4\,\text{BLK} - 2\,\text{TOV}$

Puntaje proyectado de un roster: $S(R) = \sum_{d} L(R,d)$, donde $L(R,d)$ es la **mejor asignación** de los jugadores que juegan el día $d$ a los slots titulares.

Se **maximizan dos objetivos** (NSGA-II):
1. $f_1 = g_a^w$: mi ganancia real con peso $\alpha_p$ en semanas de playoffs (como en [[Parshall 2025]]).
2. $f_2 = \hat g_b$: lo que el rival **cree** que gana según [[Modelo de sesgos del rival]] (recencia, urgencia, dotación, nombre).

Referencia escalar del artículo (línea base): $\min\ c = -(\alpha g_a^w + \beta g_b - \gamma |g_a^w - g_b|)$.

### 6. Restricciones
*¿Qué la hace inválida? ¿Se puede violar con penalización?*

| Restricción | Tipo | Manejo |
|---|---|---|
| $1 \le \lvert P_a\rvert, \lvert P_b\rvert \le 3$ | dura | **reparación** (quitar/agregar al azar) |
| Roster válido tras el cambio (tamaño máximo, límite de C, IR) | dura | **reparación**: soltar al peor jugador sobrante (su pérdida cuenta en la ganancia) |
| $P_a, P_b$ del mismo par de equipos | dura | por construcción de la representación |
| $g_a > 0$ (yo gano de verdad) | blanda | **dominancia con restricciones** de Deb / penalización |
| $\hat g_b > 0$ (el rival cree que gana) | blanda | ídem |

### 7. Línea base
*El método más tonto que puedan programar, y qué da.*

1. **Aleatorio**: muestrear $N$ intercambios de hasta 3×3 y quedarse con el mejor válido.
2. **Exhaustivo 1×1**: todos los cambios uno-por-uno, $11 \cdot 13^2 = 1{,}859$; quedarse con el mejor.
3. **GA del artículo** con pesos fijos ($\alpha=\beta=1$, $\gamma=0.25$, $\alpha_p=1.2$).

Qué da: _por medir_ (fase de implementación). Métrica: mejor $g_a^w$ válido y, para multiobjetivo, hipervolumen.

### 8. ¿Conviene un evolutivo?
*¿Hay algoritmo exacto práctico? ¿Cuánto cuesta evaluar? Dos renglones.*

Para 2 equipos y un solo objetivo, **sí** hay un exacto práctico: enumerar los ~1.6 M intercambios (cada evaluación son ~300 asignaciones pequeñas, unos ms), y lo usaremos como oráculo. El evolutivo conviene porque queremos el **frente de Pareto** entre mi ganancia y la percibida por el rival, con evaluación cara bajo incertidumbre (Monte Carlo) y cadenas multi-equipo, donde enumerar deja de ser práctico.
