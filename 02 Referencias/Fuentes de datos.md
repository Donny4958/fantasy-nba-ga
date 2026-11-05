---
tags: [referencia, datos]
consultado: 2026-11-04
---
# Fuentes de datos

## Plataforma de fantasy
- **espn-api** (Python, no oficial) — https://github.com/cwendt94/espn-api
  - Soporta football y basketball: `from espn_api.basketball import League`.
  - El objeto jugador de basketball tiene puntos totales, promedio y proyectados.
  - Ligas privadas: requieren cookies `espn_s2` y `SWID`.
- **Yahoo Fantasy API** — respaldo si la liga es de Yahoo (requiere OAuth).

## Reglas por defecto de ESPN (fantasy basketball)
- Puntos: PTS 1, 3PM 1, FGA −1, FGM 2, FTA −1, FTM 1, REB 1, AST 2, STL 4, BLK 4, TOV −2.
  Fuente: https://www.espn.com/nba/story/_/id/20800285
- Semana de matchup ESPN: lunes → domingo.
- Hay límite por defecto de centros en roster (configurable).
- Slots y tamaño de roster: configurables por el comisionado → **leerlos de la liga real**.

## NBA
- Temporada regular 2026-27: 20 oct 2026 → 11 abr 2027; 80 de 82 partidos con fecha fija, 2 dependen de la fase de grupos de la NBA Cup (4–10 dic).
  Fuentes: https://pr.nba.com/2026-27-nba-regular-season-schedule/ · https://www.foxsports.com/stories/nba/when-does-2026-27-nba-season-start-opening-night-schedule
- Calendario por equipo (PDF oficial): https://cdn.nba.com/manage/2026/08/2026-27-NBA-Regular-Season-Schedule-By-Team.pdf
- `nba_api` (Python) para estadísticas y game logs → promedios recientes.

## Política de datos
- Todo lo descargado se guarda en `data/cache/` (ignorado por git) con fecha.
- No subir cookies ni credenciales (`.env` está en `.gitignore`).
