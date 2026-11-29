# Análisis de resultados · Experimento 3 (según la ficha final)

Datos: `resultados/20261129_021021_ficha` · Reproducible con `python analisis.py resultados/20261129_021021_ficha resultados/ficha/datos.pkl` (escribe en `docs/analisis/`).
Diseño del experimento y decisiones: `docs/resultados_experimento_3.md` y `docs/decisiones_implementacion.md`.

Unidades: f₁ y f₂ son puntos de fantasy de la semana 3 a la 25 (unos 160 días). G está ponderado (×1.2 en playoffs) y R está percibido por el rival con sus sesgos. Por ejemplo, f₁ = 2,264 equivale a unos 14 puntos más por día de alineación.

---

## Parte 1 · Resultados cuantitativos

### 1.1 Calidad del frente (hipervolumen, 30 semillas por liga)

| Liga | NSGA-II mediana [Q1, Q3] | Aleatorio mediana | Razón de medias | A12 vs aleatorio | A12 vs GA artículo | A12 vs voraz |
|---|---|---|---|---|---|---|
| 1 | 747,402 [737,072, 752,638] | 320,038 | 2.34 | 1.00 | 1.00 | 1.00 |
| 2 | 897,107 [895,107, 913,089] | 454,050 | 2.00 | 1.00 | 1.00 | 1.00 |
| 3 | 329,720 [319,519, 362,674] | 147,053 | 2.33 | 1.00 | 1.00 | 1.00 |
| 4 | 404,693 [392,763, 412,657] | 194,454 | 2.06 | 1.00 | 1.00 | 1.00 |
| 5 | 595,673 [581,631, 613,913] | 223,070 | 2.61 | 1.00 | 1.00 | 1.00 |

- **A12 = 1.00 en todas las ligas** (Vargha-Delaney): cualquier corrida de NSGA-II supera a cualquier corrida de los otros métodos. No hay traslape.
- Mann-Whitney unilateral: p ≤ 1.5 × 10⁻¹¹ por liga; con las 5 ligas juntas, p = 1.1 × 10⁻³⁴ contra el aleatorio y 4.3 × 10⁻⁵¹ contra el GA del artículo.
- NSGA-II es muy estable: el rango intercuartil es de 2 a 13 % de la mediana.
- Tabla completa (media, desviación, mínimo, máximo): `docs/analisis/tabla_hipervolumen.csv`. Figura: `fig2_cajas_hipervolumen.png`.

### 1.2 Eficiencia (figura `fig1_convergencia.png`)

| Liga | HV final del aleatorio (50,000 eval.) | Evaluaciones que necesita NSGA-II para igualarlo |
|---|---|---|
| 1 | 320,038 | 1,750 |
| 2 | 454,050 | 1,500 |
| 3 | 147,053 | 2,000 |
| 4 | 194,454 | 1,500 |
| 5 | 223,070 | 1,500 |

NSGA-II alcanza en **1,500 a 2,000 evaluaciones** lo que la búsqueda aleatoria logra con 50,000: entre **25 y 33 veces más eficiente**. Su curva se aplana hacia las 15,000 a 20,000 evaluaciones, así que un presupuesto de 50,000 basta con holgura.

### 1.3 Forma y amplitud del frente (figura `fig3_frentes.png`)

| Método | Soluciones por corrida | Soluciones no dominadas al juntar 30 semillas (liga 1 a 5) | Mejor f₁ medio | Mejor f₂ medio | Corridas sin solución factible |
|---|---|---|---|---|---|
| NSGA-II | 36.3 | 62 · 48 · 43 · 47 · 52 | 1,808.8 | 735.6 | 0 de 150 |
| Aleatorio | 9.0 | 21 · 21 · 15 · 16 · 12 | 933.4 | 577.2 | 0 de 150 |
| GA del artículo | 1.8 | 3 · 8 · 2 · 3 · 3 | 21.1 | 232.8 | 35 de 150 |
| Voraz | 1.4 | 1 · 3 · 1 · 1 · 1 | 32.1 | 47.9 | 0 de 5 |

- El frente de NSGA-II **domina al del aleatorio en casi todo el rango** y llega al doble de f₁: la búsqueda aleatoria nunca encuentra los tratos de mayor ganancia.
- El **GA del artículo** solo encuentra tratos con f₁ cercano a 0. Su costo escalar busca equilibrio (γ·|g_a − g_b|), no ignora el sesgo a playoffs, pero sí ignora los sesgos del rival, y propone un solo trato. Bajo nuestro modelo, el 78 % de su población final no es factible.
- La **voraz** (tabla de valor) produce tratos "justos" en la tabla que casi no nos dejan ganancia: menos del 3 % de sus candidatos es factible.

### 1.4 Estructura de las soluciones de NSGA-II

- El **72.9 %** de las soluciones usan los 2 tratos.
- Tamaños de trato más frecuentes (damos × recibimos): 3×3 (1,032), **3×2 (1,014)**, 2×1 (193), 3×1 (168), 2×2 (118), 1×1 (9). El algoritmo prefiere tratos grandes y **consolidar**: dar 3 y recibir 2.

### 1.5 Sensibilidad (figura `fig4_sensibilidad.png`)

| Parámetro | Efecto sobre la robustez del frente base |
|---|---|
| Fama a | **Crítico.** Con a = 0 solo sigue factible el 1.8 % del frente. |
| Urgencia ρ | **Fuerte.** Con ρ = 0, el 29.9 %. |
| Dotación κ | **Moderado.** κ = 0.6 → 76.5 %; κ = 1 → 41.8 %. |
| Recencia r | Débil. r = 0 → 88.2 %; r ≥ 0.6 → 100 %. |
| Cantidad η | Nulo (100 % en todo el rango 0 a 15). |
| Riesgo λ | Nulo (mismo frente con λ = 0, 1, 2, 3). |

Más sesgo del rival (a, ρ y r mayores) amplía el frente y sube el f₁ alcanzable: un rival más sesgado es más fácil de convencer.

### 1.6 Costo computacional

Con 15 procesos en paralelo, una corrida de 50,000 evaluaciones tarda en promedio **659 s** con NSGA-II, 665 s con el aleatorio y 495 s con el GA del artículo. El experimento completo (455 corridas más la sensibilidad) tomó unas 5.5 horas de reloj.

---

## Parte 2 · Resultados cualitativos

Se decodificaron los **2,534 tratos** de todas las soluciones de NSGA-II (5 ligas, 30 semillas) a jugadores reales. Para cada lado del trato se midieron su fama (puntos por partido de 2025-26 × partidos restantes), su valor actual, sus puntos esperados en playoffs, su racha (últimos 15 días contra lo proyectado) y si el rival va en los 4 últimos lugares. Archivo: `docs/analisis/tratos_decodificados.csv`.

### 2.1 Patrones: el algoritmo aprende a usar los sesgos del rival

| Patrón | Medida | Lectura |
|---|---|---|
| **Fama** | En el **98.7 %** de los tratos damos más "nombre" del que recibimos (diferencia media: 4,395 puntos de fama) | Ofrece veteranos con buena temporada pasada y pide jugadores sin historial (novatos), que el rival infravalora. |
| **Recencia** | En el **82.4 %** damos jugadores con mejor racha reciente que los que recibimos (racha media: +83 contra −695) | Vende jugadores "calientes" y compra jugadores en mala racha. |
| **Urgencia** | Los rivales de los 4 últimos lugares reciben del **45 al 93 %** de los tratos (su peso esperado es de 27 a 36 %) | Busca a los equipos que van perdiendo, que valoran más el presente que los playoffs. |
| **Dotación** | El **93.3 %** de los tratos pide al menos un titular del rival | Aun con κ = 0.3, conviene pedir titulares y compensar con fama. |
| **Valor bruto** | Solo en el 45.5 % recibimos más puntos proyectados totales de los que damos | La ganancia viene sobre todo del **acomodo en la alineación diaria** (posiciones y días de juego) y de la consolidación, no de "ganar" el trato en la tabla de valor. |
| **Playoffs** | En el 45.1 % recibimos más puntos de playoffs de los que damos | El sesgo a playoffs pesa menos que los sesgos del rival en la forma de las soluciones. |

### 2.2 Casos de estudio (liga 1, frente global de 30 semillas)

**a) Máxima ganancia (f₁ = 2,264.2; f₂ = 10.4).** Es casi un "robo": el rival menos convencido apenas acepta.
- Con el equipo 9 (va en los 4 últimos): damos a P.J. Washington, Josh Hart y Jamal Shead; recibimos a Darius Acuff Jr., Yaxel Lendeborg y Meleek Thomas. Damos 5,959 de fama y recibimos 0, porque los tres son novatos. Recibimos más valor (6,591 contra 5,059) y más puntos de playoffs (997 contra 800).
- Con el equipo 11 (también en los 4 últimos): damos a James Harden, Toumani Camara y Klay Thompson; recibimos a Bam Adebayo, Damian Lillard y Tyrese Haliburton. Damos más fama (6,619 contra 2,903) y jugadores en buena racha (+714 contra −39), y recibimos más valor (6,767 contra 5,969).

**b) Rodilla del frente (f₁ = 70.6; f₂ = 739.8).** Un solo trato con el equipo 9: damos a James Harden, Jarrett Allen y P.J. Washington por los mismos tres novatos. Casi neutro para nosotros y muy atractivo para el rival, gracias a la fama de Harden.

**c) Máximo atractivo para el rival (f₁ = 2.9; f₂ = 761.8).** Damos a James Harden, VJ Edgecombe y Klay Thompson por los mismos tres novatos. El rival "cree" ganar mucho, pero el valor real es casi igual (6,592 contra 6,591).

Los tres casos coinciden en algo: **el algoritmo apuesta por los novatos sin historial** del equipo 9. La fama los hace invisibles para el rival, y sus proyecciones actuales son buenas.

### 2.3 Interpretación

1. **El método funciona como se planteó en la ficha.** Encuentra conjuntos de 2 tratos que nos dan ganancia y que el rival, con sus sesgos, cree que le convienen. Muchas son opciones distintas a lo largo del frente, entre el "robo" y el trato muy atractivo.
2. **Las soluciones explotan los sesgos modelados**, sobre todo la fama y la urgencia. Es justo lo que el modelo pretende (ventaja engañosa, como el artículo con los playoffs), pero tiene dos lecturas:
   - **Ética y práctica:** son tratos diseñados para que el rival los perciba mejor de lo que son. Conviene decirlo en el reporte.
   - **Validez:** como θ no está calibrado, la factibilidad real de los tratos depende de que los rivales tengan esos sesgos. Con fama 0, casi ningún trato sobrevive. La fase práctica propuesta en la ficha (calibrar θ con aceptaciones reales) es indispensable antes de usarlos.
3. **Artefacto del modelo de fama:** los novatos tienen fama 0 porque no jugaron en 2025-26. Eso exagera el efecto. Una alternativa sería usar su posición en el draft o un valor neutral.
4. **El término de riesgo λ no aporta** con la regla de rivales distintos: los dos tratos casi nunca se estorban. Puede simplificarse o justificarse como protección que rara vez se activa.
5. **NSGA-II es necesario frente a lo simple:** la búsqueda aleatoria necesita 25 a 33 veces más evaluaciones y aun así no encuentra la zona de alta ganancia. La heurística del dominio (tabla de valor) y el GA del artículo no capturan la interacción entre alineación diaria, posiciones y percepción del rival.

---

## Figuras y archivos

| Archivo | Contenido |
|---|---|
| `docs/analisis/fig1_convergencia.png` | Hipervolumen contra evaluaciones, NSGA-II y aleatorio, 5 ligas (mediana e IQR) |
| `docs/analisis/fig2_cajas_hipervolumen.png` | Cajas del hipervolumen final por método y liga |
| `docs/analisis/fig3_frentes.png` | Frentes no dominados globales por método y liga |
| `docs/analisis/fig4_sensibilidad.png` | Robustez del frente base por variante de θ y λ |
| `docs/analisis/tabla_hipervolumen.csv` | Estadística completa por liga y método (media, desv., cuartiles, A12, p) |
| `docs/analisis/tratos_decodificados.csv` | Los 2,534 tratos de NSGA-II con jugadores y atributos |
| `docs/analisis/numeros.json` | Todas las cifras de este documento |
