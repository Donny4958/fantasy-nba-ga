"""Arma los datos del motor desde SQL Server (o inventados) y las ligas simuladas.

Liga 0 = la que está guardada en la base (tablas equipos_fantasy / rosters).
Ligas 1..5 = ligas simuladas con un draft serpiente con semilla k (ADR-008: 5 ligas con
semillas distintas). Las mismas semillas dan siempre los mismos rosters.
"""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np
from scipy.optimize import linear_sum_assignment

import config
from motor import Datos, Liga

SLOTS_DEFECTO = [("PG", {"PG"}), ("SG", {"SG"}), ("G", {"PG", "SG"}), ("SF", {"SF"}),
                 ("PF", {"PF"}), ("F", {"SF", "PF"}), ("C", {"C"}), ("C", {"C"}),
                 ("UTIL", {"PG", "SG", "SF", "PF", "C"}), ("UTIL", {"PG", "SG", "SF", "PF", "C"})]
PARAMS_DEFECTO = {"w_c": 3, "ultima_semana": 25, "alpha_p": 1.2, "lambda": 2.0, "max_tratos": 2,
                  "max_jugadores": 3, "tam_roster": 13, "num_equipos": 12, "sesgo_r": 0.3,
                  "sesgo_rho": 0.05, "sesgo_rho_ult": 0.15, "sesgo_kappa": 0.3, "sesgo_eta": 5.0,
                  "sesgo_a": 0.1}
DIAS_RECENCIA = 15


def _dias_temporada():
    ini = config.INICIO_SEMANA_1
    dias = [ini + timedelta(days=i) for i in range(7 * config.NUM_SEMANAS)]
    sem = np.array([i // 7 + 1 for i in range(len(dias))])
    return dias, sem


# ============================================================ desde SQL Server
def cargar_datos_bd() -> tuple[Datos, dict]:
    import db
    with db.conexion() as cn:
        params = {**PARAMS_DEFECTO, **db.parametros(cn)}
        params["max_tratos"] = 2                         # ADR-008
        dias, sem = _dias_temporada()
        pos_dia = {d: i for i, d in enumerate(dias)}
        playoff = {r["semana"] for r in db.consulta(cn, "SELECT semana FROM semanas WHERE es_playoff = 1")} \
            or set(config.SEMANAS_PLAYOFF)

        jug = db.consulta(cn, """SELECT j.player_id, j.nombre, j.team_id, e.abreviatura
                                 FROM jugadores j LEFT JOIN equipos_nba e ON e.team_id = j.team_id
                                 WHERE j.activo = 1""")
        jugadores = {r["player_id"]: {"nombre": r["nombre"], "equipo_nba": r["abreviatura"] or "FA",
                                      "team_id": r["team_id"]} for r in jug}
        base = {r["player_id"]: (float(r["fp"]), float(r["part"])) for r in db.consulta(cn, """
            SELECT player_id, MAX(fp_por_partido) AS fp, MAX(participacion) AS part
            FROM proyecciones GROUP BY player_id""")}

        juega_eq: dict = {}
        for r in db.consulta(cn, "SELECT fecha, local_id, visitante_id FROM partidos"):
            di = pos_dia.get(r["fecha"])
            if di is None:
                continue
            for t in (r["local_id"], r["visitante_id"]):
                juega_eq.setdefault(t, np.zeros(len(dias), dtype=bool))[di] = True

        est = db.consulta(cn, "SELECT player_id, fecha, CAST(puntos_fantasy AS FLOAT) AS pts "
                              "FROM estadisticas_partido WHERE temporada = ?", config.TEMPORADA)
        corte = max((r["fecha"] for r in est), default=dias[0])
        desde = corte - timedelta(days=DIAS_RECENCIA)
        rec: dict = {}
        reales: dict = {}
        for r in est:
            if r["fecha"] > desde:
                rec.setdefault(r["player_id"], []).append(r["pts"])
            di = pos_dia.get(r["fecha"])
            if di is not None:
                reales.setdefault(di, {})[r["player_id"]] = r["pts"]
        fama = {r["player_id"]: float(r["fp_promedio"] or 0) for r in db.consulta(cn,
                "SELECT player_id, fp_promedio FROM v_promedios_temporada WHERE temporada = ?",
                config.TEMPORADA_PREVIA)}

        eleg: dict = {}
        for r in db.consulta(cn, "SELECT player_id, posicion FROM jugador_posicion"):
            eleg.setdefault(r["player_id"], set()).add(r["posicion"])
        slots_db: dict = {}
        for r in db.consulta(cn, """SELECT s.slot_id, s.slot, sp.posicion FROM slots s
                                    JOIN slot_posicion sp ON sp.slot_id = s.slot_id ORDER BY s.slot_id"""):
            slots_db.setdefault(r["slot_id"], [r["slot"], set()])[1].add(r["posicion"])

        eq = db.consulta(cn, "SELECT equipo_id, nombre, es_nuestro FROM equipos_fantasy ORDER BY equipo_id")
        rosters0 = {r["equipo_id"]: [] for r in eq}
        for r in db.consulta(cn, "SELECT equipo_id, player_id FROM rosters ORDER BY equipo_id, ronda, player_id"):
            rosters0[r["equipo_id"]].append(r["player_id"])
        liga0 = {"rosters": rosters0, "equipos": {r["equipo_id"]: r["nombre"] for r in eq},
                 "nuestro": next((r["equipo_id"] for r in eq if r["es_nuestro"]), 1)}

    v, v15, juega = {}, {}, {}
    for p, info in jugadores.items():
        fp, part = base.get(p, (0.0, 0.0))
        if fp <= 0 or p not in eleg:
            continue
        v[p] = fp * part
        v15[p] = (float(np.mean(rec[p])) if p in rec else fp) * part
        juega[p] = juega_eq.get(info["team_id"], np.zeros(len(dias), dtype=bool))
    for di in reales:                        # solo jugadores del modelo
        reales[di] = {p: x for p, x in reales[di].items() if p in v}
    datos = Datos(dias=dias, semana_dia=sem, num_semanas=config.NUM_SEMANAS, playoff=playoff,
                  jugadores={p: jugadores[p] for p in v}, elegible={p: frozenset(eleg[p]) for p in v},
                  slots=[(n, frozenset(e)) for n, e in slots_db.values()], v=v, v15=v15,
                  fama_pp={p: fama.get(p, 0.0) for p in v}, juega=juega, reales=reales, params=params,
                  nota=f"recencia: últimos {DIAS_RECENCIA} días hasta {corte}")
    liga0["rosters"] = {e: [p for p in r if p in v] for e, r in liga0["rosters"].items()}
    return datos, liga0


# ============================================================ datos inventados
def datos_demo(semilla: int = 390) -> tuple[Datos, dict]:
    rng = np.random.default_rng(semilla)
    dias, sem = _dias_temporada()
    nd = len(dias)
    juega_eq = {t: rng.random(nd) < 0.47 for t in range(30)}
    for t in juega_eq:                                   # pausa del All-Star (semana 18)
        juega_eq[t][(sem == 18) & (np.arange(nd) % 7 < 4)] = False
    opciones = [{"PG"}, {"PG", "SG"}, {"SG"}, {"SG", "SF"}, {"SF"}, {"SF", "PF"}, {"PF"}, {"PF", "C"}, {"C"}]
    nombres = ["Alvarez", "Brooks", "Castro", "Dawson", "Ellis", "Flores", "Grant", "Hughes", "Ibarra",
               "Jensen", "Kovac", "Lopez", "Moreno", "Nash", "Ortiz", "Price", "Quinn", "Reyes"]
    jugadores, v, v15, fama, eleg, juega = {}, {}, {}, {}, {}, {}
    reales: dict = {}
    for p in range(1, 12 * 13 + 180 + 1):
        t = int(rng.integers(30))
        fp = float(np.clip(rng.gamma(4.0, 6.5), 5, 60))
        part = float(rng.uniform(0.7, 1.0))
        jugadores[p] = {"nombre": f"{rng.choice(nombres)} {p}", "equipo_nba": f"T{t:02d}"}
        v[p] = fp * part
        v15[p] = max(0.0, fp * rng.normal(1, 0.2)) * part
        fama[p] = max(0.0, fp * rng.normal(1, 0.25)) if rng.random() < 0.85 else 0.0
        eleg[p] = frozenset(opciones[int(rng.integers(len(opciones)))])
        juega[p] = juega_eq[t]
        for di in np.nonzero(juega_eq[t] & (sem < 3))[0]:
            if rng.random() < part:
                reales.setdefault(int(di), {})[p] = max(0.0, rng.normal(fp, fp * 0.3))
    datos = Datos(dias=dias, semana_dia=sem, num_semanas=config.NUM_SEMANAS,
                  playoff=set(config.SEMANAS_PLAYOFF), jugadores=jugadores, elegible=eleg,
                  slots=[(n, frozenset(e)) for n, e in SLOTS_DEFECTO], v=v, v15=v15, fama_pp=fama,
                  juega=juega, reales=reales, params=dict(PARAMS_DEFECTO), nota="datos inventados")
    return datos, None


# ============================================================ draft (ligas simuladas)
def _emparejables(elegs: list, slots: list) -> int:
    if not elegs:
        return 0
    M = np.array([[1.0 if e & s else 0.0 for _, s in slots] for e in elegs])
    f, c = linear_sum_assignment(M, maximize=True)
    return int(M[f, c].sum())


def draft(datos: Datos, semilla: int, n_eq: int = 12, tam: int = 13, w_c: int = 3) -> dict:
    """Draft serpiente: cada equipo elige con algo de azar entre los 3 mejores disponibles por
    puntos esperados de w_c al final; en las primeras 10 rondas solo toma jugadores que llenen
    un puesto titular nuevo. El equipo 1 es el nuestro."""
    rng = np.random.default_rng(semilla)
    act = (datos.semana_dia >= w_c)
    valor = {p: datos.v[p] * float(datos.juega[p][act].sum()) for p in datos.v}
    disp = sorted(valor, key=lambda p: -valor[p])
    orden = [int(x) for x in rng.permutation(np.arange(1, n_eq + 1))]
    rosters = {e: [] for e in orden}
    nt = len(datos.slots)
    for ronda in range(1, tam + 1):
        for e in (orden if ronda % 2 else orden[::-1]):
            actual = _emparejables([datos.elegible[p] for p in rosters[e]], datos.slots)
            cand = []
            for p in disp:
                if ronda <= nt and actual < nt and \
                        _emparejables([datos.elegible[q] for q in rosters[e]] + [datos.elegible[p]], datos.slots) <= actual:
                    continue
                cand.append(p)
                if len(cand) == 3:
                    break
            cand = cand or disp[:1]
            w = np.array([0.6, 0.25, 0.15][:len(cand)])
            elegido = cand[int(rng.choice(len(cand), p=w / w.sum()))]
            rosters[e].append(elegido)
            disp.remove(elegido)
    return {"rosters": {e: rosters[e] for e in sorted(rosters)}, "nuestro": 1,
            "equipos": {e: ("Nuestro equipo" if e == 1 else f"Equipo {e}") for e in range(1, n_eq + 1)},
            "orden": orden}


# ============================================================ fábrica
_CACHE: dict = {}


def obtener_datos(demo: bool = False):
    k = "demo" if demo else "bd"
    if k not in _CACHE:
        _CACHE[k] = datos_demo() if demo else cargar_datos_bd()
    return _CACHE[k]


def liga(k: int = 1, demo: bool = False, datos=None, liga0=None) -> Liga:
    """Liga k: 0 = la guardada en la base (si existe), 1..5 = simuladas con semilla k."""
    if datos is None:
        datos, liga0 = obtener_datos(demo)
    if k == 0 and liga0:
        L = liga0
    else:
        L = draft(datos, semilla=max(k, 1), w_c=int(datos.params.get("w_c", 3)))
    return Liga(datos, L["rosters"], L["nuestro"], L["equipos"])


# compatibilidad con código anterior
def cargar_desde_bd():
    return liga(0)


def generar_demo(semilla: int = 390):
    return liga(1, demo=True)
