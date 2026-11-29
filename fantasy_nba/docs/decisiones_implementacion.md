# Decisiones de implementación (versión según la ficha final)

Lo que la ficha y ADR-008 dejan definido se implementó tal cual. Esta lista cubre solo lo que
no estaba fijado y hubo que decidir para poder programarlo.

## Datos

| Tema | Decisión |
|---|---|
| Puntos por partido p_i | fp_por_partido × participación (tabla `proyecciones`). fp = promedio de 2026-27 encogido hacia 2025-26 con 10 partidos virtuales; participación = (jugados + 8·0.9)/(partidos del equipo + 8). |
| Días | Del lunes de la semana w_c al domingo de la semana 25. Un jugador puede sumar el día que su equipo NBA juega. |
| Posiciones | La NBA solo publica G/F/C: G→PG,SG · F→SF,PF · C→C · G-F→SG,SF · F-C→PF,C. |
| Agente libre | Mejor agente libre elegible por puesto y día (jugadores que no están en ningún roster). Solo llena puestos que el roster no puede llenar ese día. |
| 5 ligas | Draft serpiente con semilla 1..5 (12 equipos x 13). Elige con azar entre los 3 mejores por puntos esperados restantes; en las 10 primeras rondas solo toma jugadores que llenen un puesto titular nuevo. El equipo 1 es el nuestro. |

## Bajas

| Tema | Decisión |
|---|---|
| Quién se da de baja | El de menor puntos esperados restantes. Nunca un recién llegado ni un jugador que esté en el otro trato. |
| Valores usados | Para nosotros, los reales; para el rival, los que él percibe (con recencia). |

## Sesgos del rival (ĝ_b)

ĝ_b = Σ_d λ_w(d)·[L̂(T_B',d) − L̂(T_B,d)] + A − κ·D − η·Q

| Sesgo | Decisión |
|---|---|
| Recencia (r = 0.3) | p̂ = (1 − r)·p + r·p̄15, con p̄15 = promedio de puntos en los últimos 15 días antes del último partido cargado, por la participación. Sin partidos recientes: p̄15 = p. |
| Urgencia (ρ) | λ_w = e^(−ρ (w − w_c)). Los 4 últimos lugares salen de los puntos reales de su alineación diaria en las semanas 1 y 2 (antes de w_c); ellos usan ρ = 0.15, los demás 0.05. |
| Fama (a = 0.1) | Fama de un jugador = sus puntos por partido de 2025-26 × partidos que le quedan. A = a·(fama de lo que recibe − fama de lo que entrega). Novatos: 0. |
| Dotación (κ = 0.3) | Titulares del rival = sus 10 jugadores de mayor valor percibido. D = suma, para cada titular que entrega, de lo que su alineación pierde sin él (con λ_w). Así, "valora a sus titulares 30 % más". |
| Cantidad (η = 5) | Q = \|\|P_a\| − \|P_b\|\|. El valor de los jugadores que tendría que soltar ya cuenta dentro de L̂ (las bajas se aplican al roster). |

## Restricciones

Estrictas, como en la ficha: G_1 > 0, G_2 > 0 y f₂ > 0. viol(x) = 0 si x > 0, si no −x + 10⁻⁶ (un 0 cuenta como violación).

## Algoritmo y experimento

| Tema | Decisión |
|---|---|
| Representación | Entera: 2 casillas × (B, 3 nuestros, 3 del rival) = 14 genes; 0 = vacío. Equivale a la máscara de 2 × 28 posiciones de ADR-008. |
| Parámetros NSGA-II | N = 60, p_c = 0.9, p_m = 0.2 (mejor combinación del ajuste del experimento 2), 50 % de tratos nuevos "equilibrados". |
| Presupuesto | 50,000 evaluaciones distintas por corrida (ADR-008), igual para todas las líneas base. |
| Línea base voraz | Tabla de valor = puntos esperados restantes de cada jugador (fija, sin puestos ni calendario). Por rival, los 3 tratos más "justos" (diferencia ≥ 0 para el rival, lo más cerca de 0, con menos jugadores). Se evalúan esos tratos solos y en parejas con rivales distintos. |
| GA del artículo | Un trato, c = −(g_a^w + g_b − 0.25·\|g_a^w − g_b\|), g_a > 0 y g_b > 0; inicio con todos los 1×1 favorables, población 100, élite 15 + 2 por rival, 6 mutaciones [0.2, 0.16×5], filtro 0.3. Su población final se califica con nuestros f₁ y f₂. |
| Métrica | Hipervolumen de los factibles no dominados, referencia (0, 0). Prueba de Mann-Whitney unilateral. |
| Sensibilidad | Liga 1, 5 semillas, 10,000 evaluaciones. Un parámetro a la vez: r ∈ {0, 0.6, 1}, ρ ∈ {0, 0.15, 0.3} (ρ_ult = 3ρ), κ ∈ {0, 0.6, 1}, η ∈ {0, 10, 15}, a ∈ {0, 0.3, 0.5}, λ ∈ {0, 1, 3}. Robustez = % del frente con θ base que sigue factible con la variante. |
