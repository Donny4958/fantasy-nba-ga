# Fantasy NBA · base de datos, carga de datos y calculadora de tratos

Proyecto ICC390 (Cómputo Evolutivo). Este paquete prepara los datos y la función de
evaluación que después usará el NSGA-II.

```
fantasy_nba/
├── sql/01_crear_bd.sql     esquema de SQL Server (tablas, vistas, parámetros)
├── config.py, db.py        conexión y utilidades pyodbc
├── cargar_datos.py         nba_api → SQL Server, proyecciones y liga guardada
├── probar_conexion.py      revisa la conexión a SQL Server
├── datos.py                carga los datos del motor y arma las 5 ligas simuladas (draft)
├── motor.py                evaluación según la ficha: alineación diaria, G1, G2, P, ĝ_b con sesgos, f1, f2, CV
├── ag.py                   NSGA-II (2 tratos × 7 genes enteros)
├── lineas_base.py          voraz (tabla de valor) y GA del artículo; la aleatoria está en ag.py
├── experimento_final.py    experimento según la ficha (5 ligas × 30 semillas, sensibilidad)
├── analisis.py             tablas y figuras del análisis (docs/analisis/)
├── app.py + templates/     app local: equipos, calculadora, sorteo, resultados, guía
├── correr.py, barrido.py   experimentos 1 y 2 (versión anterior, no siguen la ficha)
└── docs/                   resultados, decisiones de implementación y análisis
```

**Estado (2026-11-29):** el experimento 3 sigue la ficha final (ADR-008). Resultados en
`docs/resultados_experimento_3.md` y `docs/analisis_resultados.md`; decisiones no fijadas en la
ficha en `docs/decisiones_implementacion.md`.

**Experimento final:** `ficha_prueba.bat` (unos minutos) y luego `ficha_completo.bat` (unas 5 h con
15 núcleos; reanudable; deja 4 GB de RAM libres). Análisis:
`python analisis.py resultados/<fecha>_ficha resultados/ficha/datos.pkl`.

## 1. Requisitos

- SQL Server (Express sirve) y **ODBC Driver 18 for SQL Server**
  (https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server).
- Python 3.10 o más reciente.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (en macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```

## 2. Conexión

Por defecto usa la misma configuración que SSMS: servidor `localhost`, autenticación de Windows,
cifrado obligatorio y certificado de confianza. El driver ODBC se detecta solo. Pruébalo con:

```bash
python probar_conexion.py
```

Si tu instancia se llama
distinto (lo normal en Express es `localhost\SQLEXPRESS`) o usas usuario y contraseña:

```bash
set FNBA_SERVER=localhost\SQLEXPRESS
set FNBA_UID=sa
set FNBA_PWD=tu_contraseña
```

(En PowerShell: `$env:FNBA_SERVER="localhost\SQLEXPRESS"`.) Si tienes el driver 17, define
`FNBA_DRIVER=ODBC Driver 17 for SQL Server`.

## 3. Cargar los datos (la primera vez)

```bash
python cargar_datos.py esquema        # crea la base FantasyNBA (borra lo que hubiera)
python cargar_datos.py todo           # jugadores, calendario, estadísticas, proyecciones y liga
```

Tarda uno o dos minutos. stats.nba.com a veces es lento o bloquea redes de universidades;
si una petición falla por tiempo, vuelvan a correr ese paso.

Para **actualizar** durante la temporada (no cambia la liga):

```bash
python cargar_datos.py estadisticas
python cargar_datos.py proyecciones
```

## 4. Calculadora

```bash
python app.py            # con SQL Server
python app.py --demo     # liga inventada, sin base de datos ni internet
```

Abran http://127.0.0.1:5000. Hay dos módulos:

- **Equipos**: cada equipo con su número (B) y sus jugadores numerados del 1 al 13.
  El equipo 1 es el nuestro. Esos números son los que van en la solución.
- **Calculadora**: escriben hasta 3 tratos como `B`, `P_a` y `P_b` (por ejemplo B = 4,
  P_a = `2,5`, P_b = `7`) y muestra cada fórmula, la fórmula con los datos sustituidos y
  el resultado: α_n, g_a^w y ĝ_b de cada trato, G_a^w(S) de cada combinación, y al final
  f1, f2 y CV. La URL guarda la solución, así que pueden copiarla para revisarla después.

## 5. Correr el algoritmo genético

```bash
python correr.py --rapido      # prueba corta: 3 semillas, N = 20, 20 generaciones (1 a 2 minutos)
python correr.py               # completo: 5 configuraciones x 10 semillas, N = 40, 60 generaciones
python correr.py --configs base --semillas 30      # solo una configuración, 30 semillas
```

- `ag.py` es el NSGA-II: los mismos pasos de "Cómo calcular" (torneo, cruza entre tratos,
  6 mutaciones, reparación, regla de Deb, frentes, crowding, elitismo).
- Cada configuración se corre con NSGA-II y con una **línea base aleatoria** que gasta el
  mismo número de evaluaciones. Se comparan con el hipervolumen (referencia (0, 0)) y la prueba
  de Mann-Whitney.
- Las configuraciones están en `CONFIGS` dentro de `correr.py` (α_p y λ).
- Resultados en `resultados/<fecha_hora>/` (CSV que abren en Excel) y en SQL Server
  (tablas `ag_corridas`, `ag_generaciones`, `ag_frentes`).
- En la app, menú **Resultados**: tabla comparativa, hipervolumen por generación, frente final
  y las mejores soluciones con enlace a la calculadora para revisarlas a mano.

### Barrido largo (dejar la computadora varias horas)

```bash
python barrido.py              # o doble clic en barrido_largo.bat
python barrido.py --horas 6    # se detiene solo a las 6 horas
```

- Fase 1: prueba 54 combinaciones de N, p_c, p_m y p_equilibrado (10 semillas, 3000 evaluaciones
  cada una) y las ordena por hipervolumen (`resultados/barrido/ajuste.csv`).
- Fase 2: con la mejor combinación, las 5 configuraciones x 30 semillas, NSGA-II contra
  aleatorio con 10000 evaluaciones. Queda en `resultados/<fecha>_final/` y se ve en Resultados.
- Usa todos los núcleos menos uno. Si se interrumpe, al volver a correrlo sigue donde se quedó.

## 6. Decisiones del modelo (para la ficha y el reporte)

| Pieza | Cómo se calcula |
|---|---|
| Puntos por partido | Pesos ESPN de la ficha (columna calculada `puntos_fantasy`). |
| `fp_por_partido` | Promedio de 2026-27 encogido hacia el de 2025-26: `(n·actual + 10·previa)/(n+10)`. |
| Participación | `(jugados + 8·0.9)/(partidos_del_equipo + 8)`: castiga a los que se pierden partidos. |
| `p_{i,w}` | `partidos del equipo en la semana × participación × fp_por_partido`. |
| Posiciones | La NBA solo da G/F/C. Se aproxima G→PG,SG · F→SF,PF · C→C · G-F→SG,SF · F-C→PF,C. Se corrige en `jugador_posicion`. |
| `L(R,d)` | Alineación diaria óptima (problema de asignación con `linear_sum_assignment`). Solo juegan quienes tienen partido ese día; un puesto vacío se llena con el mejor agente libre de ese día, como en el artículo. |
| Tratos desiguales | Si el roster pasa de 13, se da de baja a los de menor proyección restante (nunca a los recién llegados). |
| `α_n` | `(n_p + n_n − α_p·n_p)/n_n`; con w_c = 3 da 0.97. |
| Liga | Draft serpiente con semilla fija (`FNBA_SEMILLA`, 390 por defecto); el equipo 1 es el nuestro. |
| `ĝ_b` | Implementado en `motor.py` con los 5 sesgos (ver `docs/decisiones_implementacion.md`). |

Los parámetros (w_c, α_p, λ, sesgos, tamaños, K de las proyecciones) están en la tabla
`parametros`; cámbienlos ahí y vuelvan a correr `proyecciones`.

## 7. Usar el motor desde el algoritmo genético

```python
import datos
from motor import Trato

liga = datos.cargar_desde_bd()
res = liga.evaluar([Trato(rival=4, dar=(1629029,), recibir=(203999,))])
f1, f2, cv = res["f1"], res["f2"], res["cv"]
```

`liga.vector_L` guarda en caché el resultado de cada roster, así que evaluar muchos hijos
parecidos sale barato.
