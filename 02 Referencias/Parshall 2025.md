---
tags: [referencia, articulo-base]
autores: Evan Parshall, Junaid Ali, Michael Zimmerman
año: 2025
fuente: arXiv:2511.17535 [cs.NE]
licencia: CC BY 4.0
pdf: "[[assets/Parshall2025_GA_Fantasy_Trades.pdf]]"
codigo: https://github.com/epparshall/Fantasy_Trade_Genetic_Optimizer
estado: leído
---
# Parshall, Ali & Zimmerman (2025) — GA para intercambios de Fantasy Football con sesgo a playoffs

## Resumen (en nuestras palabras)
GA que propone intercambios multi-jugador en una liga ESPN de NFL de 12 equipos (semana 8, 2025). Mi ganancia se pondera más en semanas 15–17; la del rival no, para que el trato **parezca** justo.

## Formulación (Sec. 3, p. 3)
- Intercambio: $P_a \subseteq T_a$, $P_b \subseteq T_b$, $|P| \le m = 3$.
- $S(R) = \sum_{w=w_c}^{17} L(R,w)$; $L$ = alineación óptima (1 QB, 2 RB, 2 WR, 1 TE, 1 FLEX, 1 K, 1 D/ST); huecos → mejor agente libre.
- $g_a = S(T'_a) - S(T_a)$, $g_b = S(T'_b) - S(T_b)$.
- $g_a^w = \sum_{w \in W_p} \alpha_p\, l_{a,w} + \sum_{w \notin W_p} \alpha_n\, l_{a,w}$, $\alpha_p = 1.2$ por defecto, $\alpha_n$ conserva el total.
- Costo: $c = -(\alpha g_a^w + \beta g_b - \gamma |g_a^w - g_b|)$ s.a. $g_a>0,\ g_b>0$.

## Algoritmo (Sec. 4, p. 4)
- Población inicial: todos los 1×1 mutuamente benéficos.
- 5000 generaciones; población 100.
- Elitismo híbrido: top 15 global + top 2 por rival.
- 6 "mutaciones": keep-same (0.2), add/remove, combine trades, exchange player, add from other trade, spawn new (0.16 c/u).
- Deduplicación, poda de redundantes (prefiere menos jugadores), filtrado probabilístico (0.3), truncamiento.

## Experimentos (Sec. 5–6)
- 5 configuraciones: Default, High Playoff ($\alpha_p=1.5$), High Alpha ($\alpha=1.2$), Low Beta ($\beta=0.8,\gamma=0.3$), Fairness ($\gamma=0.4$).
- Mejor Default: costo −30.55 (A +14.32, B +15.06).
- Líneas base mencionadas: aleatorio y GA sin sesgo — **no reportan sus resultados numéricos**.

## Debilidades que explotamos
1. Sin modelo de aceptación del rival (lo admiten en la Conclusión: *real-time opponent modeling*).
2. No hay cruza formal ni selección con presión controlada; los operadores se llaman todos "mutaciones".
3. Pesos $\alpha,\beta,\gamma$ ajustados a mano en 5 corridas → candidato natural a [[NSGA-II]].
4. Líneas base sin números; sin comparación contra óptimo exacto.
5. Intercambios desiguales (1×3) sin modelar las bajas obligatorias.

## Evidencia útil: el caso Kimani Vidal (Tabla 8, p. 17)
Proyecta 12.7 / 15.5 / 14.0 / 12.9 en semanas 8–11, 0.0 en la 12 y ≈2.4–3.0 en 13–17 (regresa O. Hampton). Aparece en casi todos los mejores intercambios. Ver interpretación correcta en [[Revisión de notas de Gemini]].

Relacionado: [[NFL vs NBA]] · [[Bibliografía]]
