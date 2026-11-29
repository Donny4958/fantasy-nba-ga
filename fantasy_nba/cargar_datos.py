"""Obtiene los datos de la NBA, calcula proyecciones y arma la liga simulada.

Uso (en orden la primera vez):
    python cargar_datos.py esquema        # crea la BD ejecutando sql/01_crear_bd.sql
    python cargar_datos.py jugadores      # equipos, jugadores y posiciones (nba_api)
    python cargar_datos.py calendario     # semanas y partidos de la temporada
    python cargar_datos.py estadisticas   # box scores de la temporada actual y la anterior
    python cargar_datos.py proyecciones   # p_{i,w} para cada jugador y semana
    python cargar_datos.py liga           # 12 equipos x 13 jugadores con un draft serpiente
    python cargar_datos.py todo           # todo lo anterior menos 'esquema'

Para actualizar durante la temporada basta:  estadisticas + proyecciones
(la liga NO se vuelve a generar a menos que lo pidan).
"""
from __future__ import annotations

import re
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

import config
import db

# Aproximación de elegibilidad: la NBA solo publica G / F / C
MAPA_POSICIONES = {
    "G": {"PG", "SG"}, "F": {"SF", "PF"}, "C": {"C"},
    "G-F": {"SG", "SF"}, "F-G": {"SG", "SF"},
    "F-C": {"PF", "C"}, "C-F": {"PF", "C"},
    "PG": {"PG"}, "SG": {"SG"}, "SF": {"SF"}, "PF": {"PF"},
}


def log(msg: str):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def _pausa():
    time.sleep(config.NBA_PAUSA)


# ---------------------------------------------------------------- esquema
def esquema():
    import pyodbc
    texto = Path(__file__).with_name("sql").joinpath("01_crear_bd.sql").read_text(encoding="utf-8")
    lotes = [b.strip() for b in re.split(r"^\s*GO\s*$", texto, flags=re.M | re.I) if b.strip()]
    cad = config.cadena_conexion().replace(f"DATABASE={config.SQL_DB};", "DATABASE=master;")
    cn = pyodbc.connect(cad, autocommit=True)
    for b in lotes:
        cn.cursor().execute(b)
    cn.close()
    log(f"Esquema creado ({len(lotes)} lotes).")


# ---------------------------------------------------------------- jugadores
def jugadores():
    from nba_api.stats.endpoints import playerindex
    from nba_api.stats.static import teams

    eq = [(t["id"], t["abbreviation"], t["city"], t["nickname"]) for t in teams.get_teams()]
    log("Descargando índice de jugadores...")
    df = playerindex.PlayerIndex(season=config.TEMPORADA, timeout=config.NBA_TIMEOUT).get_data_frames()[0]
    df = df[df["TEAM_ID"].fillna(0).astype(int) != 0]          # solo jugadores con equipo
    filas = [(int(r.PERSON_ID), f"{r.PLAYER_FIRST_NAME} {r.PLAYER_LAST_NAME}".strip(),
              int(r.TEAM_ID), (r.POSITION or None), 1) for r in df.itertuples()]

    with db.conexion() as cn:
        db.upsert(cn, "equipos_nba", ["team_id", "abreviatura", "ciudad", "nombre"], ["team_id"], eq)
        cn.cursor().execute("UPDATE jugadores SET activo = 0")
        db.upsert(cn, "jugadores", ["player_id", "nombre", "team_id", "posicion_nba", "activo"],
                  ["player_id"], filas)
        ids = [f[0] for f in filas]
        pos = [(pid, p) for pid, _, _, pn, _ in filas for p in MAPA_POSICIONES.get(pn or "", {"SF", "PF"})]
        cur = cn.cursor()
        cur.execute("DELETE FROM jugador_posicion WHERE player_id IN (SELECT player_id FROM jugadores WHERE activo = 1)")
        db.insertar(cn, "jugador_posicion", ["player_id", "posicion"], pos)
    log(f"{len(eq)} equipos, {len(ids)} jugadores activos.")


# ---------------------------------------------------------------- calendario
def _calendario_df() -> pd.DataFrame:
    try:
        from nba_api.stats.endpoints import scheduleleaguev2
        df = scheduleleaguev2.ScheduleLeagueV2(season=config.TEMPORADA,
                                               timeout=config.NBA_TIMEOUT).get_data_frames()[0]
        return pd.DataFrame({"game_id": df["gameId"], "fecha": pd.to_datetime(df["gameDateEst"]).dt.date,
                             "local_id": df["homeTeam_teamId"], "visitante_id": df["awayTeam_teamId"]})
    except Exception as e:  # respaldo: JSON público del CDN de la NBA
        log(f"ScheduleLeagueV2 falló ({e}); usando cdn.nba.com")
        import requests
        url = "https://cdn.nba.com/static/json/staticData/scheduleLeagueV2.json"
        js = requests.get(url, timeout=config.NBA_TIMEOUT).json()
        filas = [(g["gameId"], pd.to_datetime(g["gameDateEst"]).date(),
                  g["homeTeam"]["teamId"], g["awayTeam"]["teamId"])
                 for d in js["leagueSchedule"]["gameDates"] for g in d["games"]]
        return pd.DataFrame(filas, columns=["game_id", "fecha", "local_id", "visitante_id"])


def calendario():
    sem = []
    for w in range(1, config.NUM_SEMANAS + 1):
        ini = config.INICIO_SEMANA_1 + timedelta(days=7 * (w - 1))
        sem.append((w, ini, ini + timedelta(days=6), int(w in config.SEMANAS_PLAYOFF)))

    log("Descargando calendario...")
    df = _calendario_df()
    df = df[df["game_id"].astype(str).str.startswith("002")]          # solo temporada regular
    df = df[(df["local_id"] > 0) & (df["visitante_id"] > 0)]
    filas = [(str(r.game_id), config.TEMPORADA, r.fecha, int(r.local_id), int(r.visitante_id))
             for r in df.itertuples()]
    with db.conexion() as cn:
        db.upsert(cn, "semanas", ["semana", "inicio", "fin", "es_playoff"], ["semana"], sem)
        db.upsert(cn, "partidos", ["game_id", "temporada", "fecha", "local_id", "visitante_id"],
                  ["game_id"], filas)
    log(f"{len(sem)} semanas, {len(filas)} partidos de temporada regular.")


# ---------------------------------------------------------------- estadísticas
def _game_log(temporada: str) -> pd.DataFrame:
    from nba_api.stats.endpoints import leaguegamelog
    log(f"Descargando game logs {temporada}...")
    df = leaguegamelog.LeagueGameLog(season=temporada, player_or_team_abbreviation="P",
                                     season_type_all_star="Regular Season",
                                     timeout=config.NBA_TIMEOUT).get_data_frames()[0]
    _pausa()
    return df


def estadisticas():
    cols = ["player_id", "game_id", "temporada", "fecha", "team_id", "minutos",
            "pts", "fg3m", "fgm", "fga", "ftm", "fta", "reb", "ast", "stl", "blk", "tov"]
    with db.conexion() as cn:
        conocidos = {r["player_id"] for r in db.consulta(cn, "SELECT player_id FROM jugadores")}
        for temporada in (config.TEMPORADA_PREVIA, config.TEMPORADA):
            df = _game_log(temporada)
            if df.empty:
                log(f"Sin partidos en {temporada}.")
                continue
            # jugadores que ya no están en la liga: se registran como inactivos (por la FK)
            nuevos = df[~df["PLAYER_ID"].isin(conocidos)].drop_duplicates("PLAYER_ID")
            db.insertar(cn, "jugadores", ["player_id", "nombre", "activo"],
                        [(int(r.PLAYER_ID), r.PLAYER_NAME, 0) for r in nuevos.itertuples()])
            conocidos |= set(nuevos["PLAYER_ID"].astype(int))

            minutos = pd.to_numeric(df["MIN"], errors="coerce")
            filas = [(int(r.PLAYER_ID), str(r.GAME_ID), temporada, pd.to_datetime(r.GAME_DATE).date(),
                      int(r.TEAM_ID), None if pd.isna(m) else float(m),
                      *(int(getattr(r, c) or 0) for c in
                        ("PTS", "FG3M", "FGM", "FGA", "FTM", "FTA", "REB", "AST", "STL", "BLK", "TOV")))
                     for r, m in zip(df.itertuples(), minutos)]
            cn.cursor().execute("DELETE FROM estadisticas_partido WHERE temporada = ?", temporada)
            db.insertar(cn, "estadisticas_partido", cols, filas)
            cn.commit()
            log(f"{temporada}: {len(filas)} filas.")


# ---------------------------------------------------------------- proyecciones
def proyecciones(hoy: date | None = None):
    """p_{i,w} = partidos_equipo(w) * participación * fp_por_partido

    fp_por_partido: promedio de la temporada actual "encogido" hacia el de la temporada
                    previa:  (n*actual + K*previa) / (n + K),  K = k_previa
    participación:  (jugados + k_part*part_previa) / (partidos_del_equipo + k_part)
    """
    hoy = hoy or date.today()
    with db.conexion() as cn:
        P = db.parametros(cn)
        K, kp, pp = P["k_previa"], P["k_part"], P["part_previa"]
        jug = pd.DataFrame(db.consulta(cn, "SELECT player_id, team_id FROM jugadores WHERE activo = 1"))
        prom = pd.DataFrame(db.consulta(cn, "SELECT player_id, temporada, partidos_jugados, fp_promedio "
                                            "FROM v_promedios_temporada"))
        part = pd.DataFrame(db.consulta(cn, "SELECT p.fecha, p.local_id, p.visitante_id, s.semana "
                                            "FROM partidos p JOIN semanas s ON p.fecha BETWEEN s.inicio AND s.fin"))
        if prom.empty:
            prom = pd.DataFrame(columns=["player_id", "temporada", "partidos_jugados", "fp_promedio"])
        if part.empty:
            raise RuntimeError("No hay calendario. Corre: python cargar_datos.py calendario")

        # partidos por equipo y semana
        largo = pd.concat([part.rename(columns={"local_id": "team_id"})[["team_id", "semana", "fecha"]],
                           part.rename(columns={"visitante_id": "team_id"})[["team_id", "semana", "fecha"]]])
        por_semana = largo.groupby(["team_id", "semana"]).size().rename("partidos").reset_index()
        jugados_eq = largo[largo["fecha"] < hoy].groupby("team_id").size()

        act = prom[prom["temporada"] == config.TEMPORADA].set_index("player_id")
        prev = prom[prom["temporada"] == config.TEMPORADA_PREVIA].set_index("player_id")

        base = {}
        for r in jug.itertuples():
            n = float(act["partidos_jugados"].get(r.player_id, 0) or 0)
            a = float(act["fp_promedio"].get(r.player_id, 0) or 0)
            pv = prev["fp_promedio"].get(r.player_id)
            if pv is not None and not pd.isna(pv):
                fp = (n * a + K * float(pv)) / (n + K)
            else:
                fp = a
            eq_jug = float(jugados_eq.get(r.team_id, 0))
            if n == 0 and (pv is None or pd.isna(pv)):
                pa = 0.0                                      # sin ningún dato: no se proyecta
            else:
                pa = min(1.0, (n + kp * pp) / (eq_jug + kp))
            base[r.player_id] = (r.team_id, round(fp, 2), round(pa, 3))

        filas = []
        ps = por_semana.set_index(["team_id", "semana"])["partidos"]
        semanas = [r["semana"] for r in db.consulta(cn, "SELECT semana FROM semanas")]
        for pid, (tid, fp, pa) in base.items():
            for w in semanas:
                g = int(ps.get((tid, w), 0))
                filas.append((pid, w, g, fp, pa, round(g * pa * fp, 2)))
        cn.cursor().execute("DELETE FROM proyecciones")
        db.insertar(cn, "proyecciones",
                    ["player_id", "semana", "partidos", "fp_por_partido", "participacion", "puntos"], filas)
    log(f"{len(filas)} proyecciones ({len(base)} jugadores x {len(semanas)} semanas).")


# ---------------------------------------------------------------- liga simulada
def _tamano_emparejamiento(elegibles: list[set], slots: list[set]) -> int:
    from scipy.optimize import linear_sum_assignment
    if not elegibles:
        return 0
    M = np.array([[1.0 if e & s else 0.0 for s in slots] for e in elegibles])
    f, c = linear_sum_assignment(M, maximize=True)
    return int(M[f, c].sum())


def liga():
    """Draft serpiente de 12 equipos x 13 rondas.

    Cada equipo elige, con algo de azar, entre los 3 mejores disponibles por proyección
    restante. En las primeras 10 rondas solo toma jugadores que llenen un puesto titular
    nuevo, para que todos los rosters puedan alinear los 10 puestos.
    """
    rng = np.random.default_rng(config.SEMILLA_LIGA)
    with db.conexion() as cn:
        P = db.parametros(cn)
        n_eq, tam, wc = int(P["num_equipos"]), int(P["tam_roster"]), int(P["w_c"])
        valor = {r["player_id"]: float(r["puntos_resto"] or 0) for r in db.consulta(cn, """
            SELECT j.player_id, t.puntos_resto FROM jugadores j
            JOIN v_proyeccion_total t ON t.player_id = j.player_id WHERE j.activo = 1""")}
        eleg: dict[int, set] = {}
        for r in db.consulta(cn, "SELECT player_id, posicion FROM jugador_posicion"):
            eleg.setdefault(r["player_id"], set()).add(r["posicion"])
        slots: dict[int, set] = {}
        for r in db.consulta(cn, "SELECT slot_id, posicion FROM slot_posicion"):
            slots.setdefault(r["slot_id"], set()).add(r["posicion"])
        slots_l = list(slots.values())

        disponibles = sorted((p for p in valor if p in eleg), key=lambda p: -valor[p])
        orden = rng.permutation(np.arange(1, n_eq + 1)).tolist()
        rosters = {e: [] for e in orden}
        n_titulares = len(slots_l)
        for ronda in range(1, tam + 1):
            seq = orden if ronda % 2 == 1 else orden[::-1]
            for e in seq:
                actual = _tamano_emparejamiento([eleg[p] for p in rosters[e]], slots_l)
                cand = []
                for p in disponibles:
                    if ronda <= n_titulares and actual < n_titulares:
                        if _tamano_emparejamiento([eleg[q] for q in rosters[e]] + [eleg[p]], slots_l) <= actual:
                            continue
                    cand.append(p)
                    if len(cand) == 3:
                        break
                if not cand:                       # no debería pasar; por si acaso
                    cand = disponibles[:1]
                pesos = np.array([0.6, 0.25, 0.15][:len(cand)])
                elegido = cand[rng.choice(len(cand), p=pesos / pesos.sum())]
                rosters[e].append(elegido)
                disponibles.remove(elegido)

        cur = cn.cursor()
        cur.execute("DELETE FROM rosters")
        cur.execute("DELETE FROM equipos_fantasy")
        db.insertar(cn, "equipos_fantasy", ["equipo_id", "nombre", "es_nuestro", "orden_draft"],
                    [(e, "Nuestro equipo" if e == 1 else f"Equipo {e}", int(e == 1), orden.index(e) + 1)
                     for e in range(1, n_eq + 1)])
        db.insertar(cn, "rosters", ["equipo_id", "player_id", "ronda"],
                    [(e, p, i + 1) for e, r in rosters.items() for i, p in enumerate(r)])
    log(f"Liga creada: {n_eq} equipos x {tam}. Nuestro equipo eligió en el lugar {orden.index(1) + 1}.")


COMANDOS = {"esquema": esquema, "jugadores": jugadores, "calendario": calendario,
            "estadisticas": estadisticas, "proyecciones": proyecciones, "liga": liga}

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in (*COMANDOS, "todo"):
        print(__doc__)
        sys.exit(1)
    if sys.argv[1] == "todo":
        for c in ("jugadores", "calendario", "estadisticas", "proyecciones", "liga"):
            COMANDOS[c]()
    else:
        COMANDOS[sys.argv[1]]()
