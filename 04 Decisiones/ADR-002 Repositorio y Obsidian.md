---
tags: [decision]
estado: aceptada
fecha: 2026-11-04
decidieron: Paul Cruz Gómez, Luis Andrés Mendivil Aguilera
---
# ADR-002 — Repositorio Git privado + bóveda de Obsidian

## Contexto
Somos dos personas y necesitamos historial de referencias, ediciones y decisiones. La primera fase es solo teoría.

## Decisión
- Un repo **privado** en GitHub con ambos como colaboradores.
- Todo en Markdown, organizado como bóveda de Obsidian (wikilinks, frontmatter).
- Decisiones como ADR en `04 Decisiones/`; sesiones en `05 Bitácora/`.
- El código vivirá en el mismo repo (`src/`) cuando empiece la fase 2.

## Consecuencias
- (+) Historial completo y revisión por PR.
- (+) Obsidian muestra el grafo de relaciones entre notas.
- (−) Conflictos de merge si los dos editan la misma nota: trabajar en ramas y notas separadas.
