# Fantasy NBA Trade Optimizer — ICC390 Cómputo Evolutivo

Bóveda de **Obsidian** + repositorio Git del proyecto final.
Fase actual: **teoría** (sin código todavía).

## Cómo usarla
1. Clonar el repo.
2. En Obsidian: *Open folder as vault* → seleccionar esta carpeta.
3. Empezar por [[00 Inicio]].
4. (Opcional) Plugin comunitario **Obsidian Git** para hacer commit/pull desde Obsidian.

## Estructura
| Carpeta | Contenido |
|---|---|
| `01 Proyecto/` | Contexto, viabilidad, ficha ICC390 |
| `02 Referencias/` | Notas de lectura, bibliografía, fuentes de datos, revisión de notas externas |
| `03 Teoría/` | Formulación, sesgos, operadores, NSGA-II, NFL vs NBA |
| `04 Decisiones/` | Registro de decisiones (ADR): qué se decidió, por qué, quién |
| `05 Bitácora/` | Una nota por sesión de trabajo |
| `Plantillas/` | Plantillas para ADR, referencias y bitácora |
| `assets/` | PDFs (artículo base CC BY 4.0, ficha en blanco) y archivos fuente |

## Convenciones de trabajo en pareja
- Una rama por tema (`teoria/sesgos`, `ficha`, …) y Pull Request para revisar al otro.
- Toda decisión que cambie el alcance va en `04 Decisiones/` como ADR.
- Cada afirmación tomada de una fuente lleva enlace a su nota en `02 Referencias/`.
- Estado de las notas en el frontmatter: `estado: borrador | revisión | final`.
