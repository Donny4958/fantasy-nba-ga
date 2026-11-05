---
tags: [teoria, sesgos, aporte]
estado: borrador
---
# Modelo de valor percibido por el rival

**Problema en el artículo:** el único criterio de aceptación es $g_b > 0$ con proyecciones "objetivas". Un humano no evalúa así.

## Ganancia percibida
$$\hat g_b = \sum_{w \ge w_c} \lambda_w \big(\hat L(T'_B,w) - \hat L(T_B,w)\big) \;+\; A(P_a,P_b) \;-\; \kappa\, D(P_b) \;-\; \eta\, Q(P_a,P_b)$$

| Término | Sesgo | Definición propuesta | Fundamento |
|---|---|---|---|
| $\hat L$ con $\hat p_i = (1-r)\,p_i + r\,\bar p_i^{(15d)}$ | **Recencia / mano caliente** | el rival mezcla la proyección con el promedio de los últimos 15 días | Gilovich et al. 1985 |
| $\lambda_w$ decreciente en $w$ | **Urgencia (win-now)** | $\lambda_w = e^{-\rho (w-w_c)}$, $\rho$ mayor si el rival va abajo en la tabla | — (hipótesis) |
| $A(P_a,P_b)$ | **Anclaje por nombre** | bono ∝ diferencia de ranking/ADP de lo recibido vs. entregado | Tversky & Kahneman 1974 |
| $D(P_b)$ | **Efecto dotación** | valor de los titulares propios que el rival entrega | Kahneman, Knetsch & Thaler 1990 |
| $Q(P_a,P_b)$ | **Cantidad / asimetría** | $\lvert\lvert P_a\rvert - \lvert P_b\rvert\rvert$ + valor de los jugadores que tendría que soltar | — |

Referencias completas en [[Bibliografía]].

## Parámetros y calibración
$\theta = (r, \rho, \kappa, \eta, \text{peso de } A)$
- **Fase teórica:** valores supuestos + análisis de sensibilidad.
- **Fase práctica:** ajustar $\theta$ con las respuestas reales (aceptó/rechazó) vía regresión logística: $P(\text{acepta}) = \sigma(\hat g_b(\theta))$.

## Ejemplo motivador (NFL, del artículo)
Kimani Vidal: valor alto sem. 8–11, casi nulo sem. 13–17. Un rival con urgencia ($\rho$ alto) y recencia ($r$ alto) lo sobrevalora. Equivalente NBA: suplente con minutos inflados por lesión del titular, o estrella de un equipo que probablemente tanquee en marzo.

## Preguntas abiertas
- ¿Un solo $\theta$ para todos los rivales o uno por rival?
- ¿Cómo evitar que el modelo "aprenda" a proponer tratos abusivos que provoquen veto?
