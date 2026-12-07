# Intercambios en Fantasy NBA con sesgo a playoffs · NSGA-II

Proyecto final de **ICC390 Cómputo Evolutivo**.
Equipo NBA: Paul Cruz Gomez · Luis Andres Mendivil Aguilera.

El algoritmo decide qué intercambios proponer (1 o 2 tratos, cada uno con un rival distinto y hasta
3 jugadores por lado) para que nuestro equipo de fantasy sume más puntos, sobre todo en los playoffs
(f1), y que cada rival crea que su trato también le conviene (f2). Se resuelve con **NSGA-II** y se
compara contra tres líneas base (aleatoria, voraz con tabla de valor y el GA de Parshall et al., 2025)
en 5 ligas simuladas × 30 semillas × 50,000 evaluaciones.

## Ejecutar rápido (sin base de datos)

Requiere Python 3.10 o más reciente.

```bash
cd fantasy_nba
python -m venv .venv
.venv\Scripts\activate            # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt

python ejecutar_ag.py --demo                       # una corrida del NSGA-II con una liga inventada
python ejecutar_ag.py --demo --evaluaciones 5000   # versión corta (segundos)
python app.py --demo                               # app local en http://127.0.0.1:5000
```

`ejecutar_ag.py` imprime cada generación (evaluaciones, hipervolumen, tamaño del frente, mejor f1 y f2)
y al final el frente de Pareto y el mejor individuo con los nombres de los jugadores.
En Windows también se puede hacer doble clic en `fantasy_nba/video_ag.bat`.

## Ejecutar con datos reales de la NBA

Necesita SQL Server (Express sirve) y ODBC Driver 18. Los pasos completos están en
[`fantasy_nba/README.md`](fantasy_nba/README.md). En resumen:

```bash
cd fantasy_nba
python probar_conexion.py
python cargar_datos.py esquema
python cargar_datos.py todo            # nba_api → SQL Server (uno o dos minutos)
python ejecutar_ag.py                  # liga 1, semilla 1, 50,000 evaluaciones (unos 10 minutos)
python experimento_final.py            # experimento completo de la ficha (unas 5 h con 15 núcleos)
python analisis.py resultados/<fecha>_ficha resultados/ficha/datos.pkl
```

## Estructura

| Ruta | Contenido |
|---|---|
| `fantasy_nba/` | Código: datos (`cargar_datos.py`, `datos.py`), evaluación (`motor.py`), NSGA-II (`ag.py`), líneas base (`lineas_base.py`), experimento (`experimento_final.py`), análisis y app Flask |
| `fantasy_nba/docs/` | Resultados del experimento final, análisis, figuras y decisiones de implementación |
| `fantasy_nba/resultados/20261129_021021_ficha/` | Datos del experimento final (resúmenes, frentes, estadística, sensibilidad) |
| `Entregables/` | Ficha de especificación y presentación de la propuesta |
| `01 Proyecto/` … `05 Bitácora/` | Bóveda de Obsidian: contexto, referencias, teoría, decisiones (ADR) y bitácora |
| `assets/` | Artículo base (Parshall, Ali y Zimmerman 2025, CC BY 4.0), ficha en blanco y plantilla |

## Resultados principales

- Hipervolumen medio: NSGA-II 595,959 · aleatorio 267,112 · GA del artículo 3,544 · tabla de valor 1,412
  (A12 = 1.00 y p ≤ 1.5 × 10⁻¹¹ en cada liga).
- NSGA-II alcanza el resultado final del aleatorio con 1,500 a 2,000 evaluaciones (unas 30 veces menos).
- Detalle en `fantasy_nba/docs/resultados_experimento_3.md` y `fantasy_nba/docs/analisis_resultados.md`.

## Bóveda de Obsidian

La carpeta raíz también es una bóveda de Obsidian (*Open folder as vault*); empezar por `00 Inicio.md`.
