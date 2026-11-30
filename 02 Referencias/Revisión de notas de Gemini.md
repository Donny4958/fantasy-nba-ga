---
tags: [referencia, revision]
fuente: "[[assets/notas_gemini_original.txt]]"
revisado: 2026-11-04
estado: final
---
# Revisión de las notas generadas con Gemini

Contrastadas línea por línea contra [[Parshall 2025]]. Las ideas de mejora son buenas; hay errores de interpretación y cifras sin sustento.

| #   | Afirmación de Gemini                                                           | Verificación                                                                                                                     | Qué hacemos                                               |
| --- | ------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| 1   | Datos de Kimani Vidal (sem. 8–11 altos, 13–17 ≈2.5; Hampton 0.0 hasta sem. 12) | ✅ Correctos (Tabla 8). Sem. 12 de Vidal = 0.0 (bye)                                                                              | Usar como ejemplo motivador                               |
| 2   | "El algoritmo **no se da cuenta** de que entrega un jugador que vale cero"     | ❌ $g_b$ suma honestamente toda la proyección; la ventaja en playoffs es **intencional** (sesgo $\alpha_p$, "deceptive fairness") | Reformular: el hueco es **no modelar si el rival acepta** |
| 3   | Tabla 2: Vidal por Njoku + Maye + Wilson (1×3)                                 | ✅ Correcto (fila −29.41)                                                                                                         | Motiva penalizar asimetría y modelar bajas                |
| 4   | No hay cruza ni selección por torneo; 6 "mutaciones" con 0.16                  | ✅ Mayormente: keep-same es 0.2. Sí hay selección (elitismo + truncamiento, tipo $(\mu+\lambda)$)                                 | Ver [[Representación y operadores]]                       |
| 5   | Corren 5 configuraciones "(Default, High Alpha, Low Beta, Fairness)"           | ⚠️ Son 5 pero lista 4; falta **High Playoff**                                                                                    | Corregido en notas                                        |
| 6   | $\alpha_p = 1.5$ en la ficha                                                   | ⚠️ Default es **1.2**; 1.5 es "High Playoff"                                                                                     | Usar 1.2 como base                                        |
| 7   | $\lvert\Omega\rvert = 11 \cdot 833^2 = 7{,}632{,}779$ (NFL, $R=17$)            | ✅ Aritmética correcta                                                                                                            | En NBA ($R=13$): 1,563,419                                |
| 8   | Cadenas de 3 equipos "> $5\times10^{12}$"                                      | ❓ Sin derivación ni fuente                                                                                                       | Derivar nosotros o no usar                                |
| 9   | "Evaluar toma < 1 ms"                                                          | ❓ No aparece en el artículo                                                                                                      | **Medir**                                                 |
| 10  | "Rompe la linealidad e impide programación entera"                             | ❓ Discutible: la alineación es una asignación pequeña; un exacto 2-equipos es enumerable                                         | Ver [[Viabilidad]] (sección 2)                            |
| 11  | Ficha escrita para NFL                                                         | —                                                                                                                                | Reescrita para NBA en [[Ficha ICC390]]                    |

Conservamos el original sin modificar en `assets/notas_gemini_original.txt`.
