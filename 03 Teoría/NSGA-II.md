---
tags: [teoria, multiobjetivo, aporte]
estado: borrador
---
# NSGA-II en lugar de pesos a mano

## Motivación
[[Parshall 2025]] escalariza con $c = -(\alpha g_a^w + \beta g_b - \gamma|g_a^w - g_b|)$ y corre **5 configuraciones** para explorar el compromiso. Cada corrida da un punto; los puntos en zonas no convexas del frente ni siquiera son alcanzables con suma ponderada.

## Objetivos
- $f_1 = g_a^w$ (maximizar): mi ganancia real con sesgo a playoffs.
- $f_2 = \hat g_b$ (maximizar): lo que el rival percibe → [[Modelo de sesgos del rival]].
- $f_3$ (opcional, minimizar): $|P_a| + |P_b|$, simplicidad del trato.

## Restricciones
$g_a > 0$, $\hat g_b > 0$ con **dominancia con restricciones** (Deb 2000): factible domina a infactible; entre infactibles gana la de menor violación.

## Componentes del algoritmo (Deb et al. 2002)
1. Ordenamiento rápido por frentes no dominados.
2. Distancia de *crowding* para diversidad dentro del frente.
3. Torneo binario por (rango, crowding).
4. Reemplazo elitista $(\mu+\lambda)$.

## Salida e interpretación
El frente va del **"robo"** (alto $f_1$, bajo $f_2$) al **"trato irresistible"** (alto $f_2$, menor $f_1$). El usuario elige el punto según qué tan negociador es el rival.

## Evaluación
- **Hipervolumen** respecto a un punto de referencia $(0,0)$.
- Comparar el frente vs. los 5 puntos de las escalarizaciones del artículo.
- En la instancia 2-equipos, comparar vs. el **frente exacto** obtenido por enumeración.

Decisión: [[ADR-004 Multiobjetivo con NSGA-II]]
