"""Motor de evaluación según la ficha final (ICC390, ADR-008).

Solución: 1 o 2 tratos τ_j = (B_j, P_a^j, P_b^j), con rivales distintos.

    p_i           puntos esperados por partido = fp_por_partido · participación
    L(R,d)        alineación óptima del día d (asignación jugador → puesto; los puestos
                  vacíos se llenan con el mejor agente libre elegible de ese día)
    G_j           g_a^w(τ_j) = Σ_d α_{w(d)} [L(T_a',d) − L(T_a,d)]   (τ_j aplicado solo)
    G_ambos       lo mismo con los dos tratos aplicados juntos
    P             max(0, −G_ambos)
    R_j           ĝ_{B_j}(τ_j): lo que el rival CREE ganar (5 sesgos, ver ghat_b)

    f1 = G_1 + G_2 − λ·P        f2 = mín(R_1, R_2)
    CV = viol(G_1) + viol(G_2) + viol(f2),  viol(x) = 0 si x > 0 (restricciones estrictas)
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import linear_sum_assignment

_M = 1e4      # primero llenar puestos con jugadores propios, luego con agentes libres
_NEG = -1e9
EPS = 1e-6
# Topes de memoria de las cachés (cuando se llenan se vacían). Sin tope, una corrida de
# 50,000 evaluaciones puede ocupar varios GB por proceso.
# experimento_final.py los ajusta con la memoria libre (variables de entorno).
import os as _os
MAX_CACHE_DIA = int(_os.getenv("FNBA_CACHE_DIA", 300_000))   # ≈ 250 bytes por entrada
MAX_CACHE_VEC = int(_os.getenv("FNBA_CACHE_VEC", 15_000))    # ≈ 2 KB por entrada


@dataclass(frozen=True)
class Trato:
    rival: int
    dar: tuple[int, ...]       # P_a: jugadores (player_id) que damos
    recibir: tuple[int, ...]   # P_b: jugadores (player_id) que recibimos


def viol(x: float) -> float:
    """Violación de una restricción estricta x > 0."""
    return 0.0 if x > 0 else (-x + EPS)


# ======================================================================= datos (sin liga)
@dataclass
class Datos:
    """Todo lo que no depende de cómo se repartieron los jugadores entre equipos."""
    dias: list                       # fechas de la temporada de fantasy (semana 1 a la última)
    semana_dia: np.ndarray           # semana de cada día
    num_semanas: int
    playoff: set
    jugadores: dict                  # pid -> {nombre, equipo_nba}
    elegible: dict                   # pid -> frozenset de posiciones
    slots: list                      # [(nombre, frozenset posiciones)]
    v: dict                          # pid -> puntos esperados por partido (fp · participación)
    v15: dict                        # pid -> promedio de los últimos 15 días · participación
    fama_pp: dict                    # pid -> puntos por partido de la temporada anterior
    juega: dict                      # pid -> np.bool_[dias]
    reales: dict                     # índice de día -> {pid: puntos reales}  (semanas ya jugadas)
    params: dict                     # parámetros por defecto (tabla `parametros`)
    nota: str = ""


# ======================================================================= liga
class Liga:
    def __init__(self, datos: Datos, rosters: dict, nuestro: int, equipos: dict, params: dict | None = None):
        self.d = datos
        self.rosters = {e: list(r) for e, r in rosters.items()}
        self.nuestro = nuestro
        self.equipos = equipos
        self.params = dict(datos.params)
        if params:
            self.params.update(params)
        self.jugadores = datos.jugadores
        self.elegible = datos.elegible
        self.slots = datos.slots
        self.playoff = datos.playoff
        self.num_semanas = datos.num_semanas
        pool = list(datos.v)
        self.idx = {p: i for i, p in enumerate(pool)}
        S = len(self.slots)
        self._elig = {p: np.array([bool(datos.elegible.get(p, frozenset()) & el) for _, el in self.slots])
                      for p in pool}
        # máscara de bits de jugadores que juegan cada día
        nd = len(datos.dias)
        self.juega_mask = [0] * nd
        for p in pool:
            b = 1 << self.idx[p]
            for di in np.nonzero(datos.juega[p])[0]:
                self.juega_mask[di] |= b
        en_roster = {p for r in self.rosters.values() for p in r}
        self.agentes_libres = [p for p in pool if p not in en_roster]
        self._S = S
        self._preparar()

    # ------------------------------------------------------------------ parámetros
    def reconfigurar(self, **cambios):
        self.params.update({k: float(v) for k, v in cambios.items() if v is not None})
        self._preparar()

    def _preparar(self):
        P, D = self.params, self.d
        wc, ult = int(P.get("w_c", 3)), int(P.get("ultima_semana", D.num_semanas))
        self.dias_act = np.nonzero((D.semana_dia >= wc) & (D.semana_dia <= ult))[0]
        sem = D.semana_dia[self.dias_act]
        self.sem_act = sem
        ap = P.get("alpha_p", 1.2)
        es_p = np.array([w in D.playoff for w in sem])
        semanas = sorted(set(sem.tolist()))
        n_p = sum(1 for w in semanas if w in D.playoff)
        n_n = len(semanas) - n_p
        self.alpha_n = (n_p + n_n - ap * n_p) / n_n if n_n else 1.0
        self.alpha_p = ap
        self.alfa_dia = np.where(es_p, ap, self.alpha_n)
        r = P.get("sesgo_r", 0.3)
        self.val = {"real": dict(D.v),
                    "perc": {p: (1 - r) * D.v[p] + r * D.v15.get(p, D.v[p]) for p in D.v}}
        # mejor agente libre por puesto y día (valores reales y percibidos)
        self.fa = {}
        for modo in ("real", "perc"):
            fa = np.zeros((len(D.dias), self._S))
            vals = self.val[modo]
            for p in self.agentes_libres:
                fa = np.maximum(fa, (D.juega[p] * vals[p])[:, None] * self._elig[p][None, :])
            self.fa[modo] = fa
        # filas precalculadas para armar rápido la matriz de asignación
        S = self._S
        self._filas = {m: {p: np.where(self._elig[p], _M + self.val[m][p], _NEG) for p in D.v} for m in self.val}
        self._relleno = {}
        for m in self.val:
            R = np.full((len(D.dias), S, S), _NEG)
            R[:, np.arange(S), np.arange(S)] = self.fa[m]
            self._relleno[m] = R
        self._cache_dia = {}
        self._cache_vec = {}
        self._clasificacion()

    # ------------------------------------------------------------------ alineación
    def _L_dia(self, jug: list, di: int, modo: str) -> float:
        filas = self._filas[modo]
        F = self._relleno[modo][di]
        n = len(jug)
        B = np.concatenate([np.array([filas[p] for p in jug]), F]) if n else F
        f, c = linear_sum_assignment(B, maximize=True)
        return float(B[f, c].sum() - _M * np.count_nonzero(f < n))

    def vector(self, roster, modo: str = "real") -> np.ndarray:
        """L(R,d) para cada día activo (w_c en adelante)."""
        key = (modo, frozenset(roster))
        if key in self._cache_vec:
            return self._cache_vec[key]
        if len(self._cache_vec) > MAX_CACHE_VEC:
            self._cache_vec.clear()
        if len(self._cache_dia) > MAX_CACHE_DIA:
            self._cache_dia.clear()
        rm = 0
        for p in roster:
            rm |= 1 << self.idx[p]
        out = np.empty(len(self.dias_act))
        for k, di in enumerate(self.dias_act):
            m = rm & self.juega_mask[di]
            kd = (modo, di, m)
            v = self._cache_dia.get(kd)
            if v is None:
                v = self._L_dia([p for p in roster if (m >> self.idx[p]) & 1], di, modo)
                self._cache_dia[kd] = v
            out[k] = v
        self._cache_vec[key] = out
        return out

    def por_semana(self, vec) -> dict:
        out = {}
        for w, x in zip(self.sem_act, vec):
            out[int(w)] = out.get(int(w), 0.0) + float(x)
        return out

    def resto(self, p: int, modo: str = "real") -> float:
        """Puntos esperados de un jugador de w_c al final (para elegir bajas y la tabla de valor)."""
        return float(self.val[modo][p] * self.d.juega[p][self.dias_act].sum())

    def alineacion(self, roster, di: int, modo: str = "real") -> list[dict]:
        jug = [p for p in roster if self.d.juega[p][di]]
        vals = self.val[modo]
        S, n = self._S, len(jug)
        B = np.full((n + S, S), _NEG)
        if n:
            B[:n] = np.where(np.array([self._elig[p] for p in jug]), _M + np.array([vals[p] for p in jug])[:, None], _NEG)
        B[n + np.arange(S), np.arange(S)] = self.fa[modo][di]
        f, c = linear_sum_assignment(B, maximize=True)
        return [{"slot": self.slots[cc][0], "nombre": self.jugadores[jug[ff]]["nombre"] if ff < n else "(agente libre)",
                 "puntos": round(float(B[ff, cc] - (_M if ff < n else 0)), 1)} for ff, cc in sorted(zip(f, c), key=lambda x: x[1])]

    # ------------------------------------------------------------------ clasificación (urgencia)
    def _clasificacion(self):
        """Puntos reales de cada equipo en las semanas ya jugadas (antes de w_c).
        Los 4 últimos lugares usan ρ_ult (más urgencia)."""
        wc = int(self.params.get("w_c", 3))
        dias = [di for di in range(len(self.d.dias)) if self.d.semana_dia[di] < wc]
        pts = {}
        for e, r in self.rosters.items():
            tot = 0.0
            for di in dias:
                reales = self.d.reales.get(di, {})
                jug = [p for p in r if p in reales]
                if not jug:
                    continue
                S, n = self._S, len(jug)
                B = np.full((n, S), _NEG)
                v = np.array([reales[p] for p in jug])
                B[:] = np.where(np.array([self._elig[p] for p in jug]), _M + v[:, None], _NEG)
                f, c = linear_sum_assignment(B, maximize=True)
                tot += float(np.sum(np.where(B[f, c] > _NEG / 2, B[f, c] - _M, 0)))
            pts[e] = tot
        orden = sorted(pts, key=lambda e: pts[e])
        self.puntos_jugados = pts
        self.ultimos4 = set(orden[:4]) if any(pts.values()) else set()

    def rho(self, equipo: int) -> float:
        P = self.params
        return P.get("sesgo_rho_ult", 0.15) if equipo in self.ultimos4 else P.get("sesgo_rho", 0.05)

    # ------------------------------------------------------------------ tratos
    def roster_despues(self, equipo, salen, entran, protegidos=(), modo="real"):
        salen = set(salen)
        entran = list(entran)
        r = [p for p in self.rosters[equipo] if p not in salen] + entran
        exceso = len(r) - int(self.params.get("tam_roster", 13))
        bajas = []
        if exceso > 0:
            prot = set(entran) | set(protegidos)
            cand = sorted((p for p in r if p not in prot), key=lambda p: self.resto(p, modo))
            bajas = cand[:exceso]
            r = [p for p in r if p not in bajas]
        return r, bajas

    def validar(self, tratos: list[Trato]) -> list[str]:
        err = []
        m = int(self.params.get("max_jugadores", 3))
        k = int(self.params.get("max_tratos", 2))
        if not 1 <= len(tratos) <= k:
            err.append(f"Debe haber de 1 a {k} tratos.")
        nuestro = set(self.rosters[self.nuestro])
        rivales = [t.rival for t in tratos]
        if len(rivales) != len(set(rivales)):
            err.append("Los tratos deben ser con rivales distintos.")
        dados = []
        for j, t in enumerate(tratos, 1):
            if t.rival == self.nuestro or t.rival not in self.rosters:
                err.append(f"Trato {j}: rival inválido.")
                continue
            if not 1 <= len(t.dar) <= m or not 1 <= len(t.recibir) <= m:
                err.append(f"Trato {j}: de 1 a {m} jugadores por lado.")
            if not set(t.dar) <= nuestro:
                err.append(f"Trato {j}: entregas jugadores que no son tuyos.")
            if not set(t.recibir) <= set(self.rosters[t.rival]):
                err.append(f"Trato {j}: pides jugadores que no son del rival.")
            dados += t.dar
        if len(dados) != len(set(dados)):
            err.append("Un mismo jugador nuestro aparece en los dos tratos.")
        return err

    def ganancia_a(self, tratos, protegidos=()) -> dict:
        """g_a^w con los tratos dados aplicados juntos. 'protegidos': jugadores de otro trato
        que no se pueden dar de baja."""
        salen = [p for t in tratos for p in t.dar]
        entran = [p for t in tratos for p in t.recibir]
        despues, bajas = self.roster_despues(self.nuestro, salen, entran, protegidos)
        antes_v, despues_v = self.vector(self.rosters[self.nuestro]), self.vector(despues)
        l = despues_v - antes_v
        return {"gw": float((self.alfa_dia * l).sum()), "g": float(l.sum()), "l": l, "bajas": bajas,
                "S_antes": float(antes_v.sum()), "S_despues": float(despues_v.sum())}

    def ganancia_b(self, t: Trato) -> dict:
        """g_b real (sin sesgos, sin ponderar)."""
        despues, bajas = self.roster_despues(t.rival, t.recibir, t.dar)
        a, d = self.vector(self.rosters[t.rival]), self.vector(despues)
        return {"g": float((d - a).sum()), "bajas": bajas}

    def ghat_b(self, t: Trato) -> dict:
        """Ganancia percibida por el rival (Modelo de sesgos del rival):
            ĝ_b = Σ_d λ_w(d)·[L̂(T_B',d) − L̂(T_B,d)] + A − κ·D − η·Q
        L̂ usa p̂ = (1 − r)·p + r·p̄(15 días)                         (recencia)
        λ_w = e^{−ρ (w − w_c)}, ρ mayor si va en los 4 últimos        (urgencia)
        A = a·(fama de lo que recibe − fama de lo que entrega)          (fama / anclaje)
        D = aporte a su alineación de los titulares que entrega         (dotación)
        Q = | |P_a| − |P_b| |                                           (cantidad)
        """
        P = self.params
        B = t.rival
        wc = int(P.get("w_c", 3))
        rho = self.rho(B)
        lam = np.exp(-rho * (self.sem_act - wc))
        despues, bajas = self.roster_despues(B, t.recibir, t.dar, modo="perc")
        antes_v = self.vector(self.rosters[B], "perc")
        urg = float((lam * (self.vector(despues, "perc") - antes_v)).sum())
        # fama: puntos por partido de la temporada pasada × partidos que le quedan
        fama = lambda p: self.d.fama_pp.get(p, 0.0) * float(self.d.juega[p][self.dias_act].sum())
        A = P.get("sesgo_a", 0.1) * (sum(fama(p) for p in t.dar) - sum(fama(p) for p in t.recibir))
        # dotación: titulares = sus 10 mejores por valor percibido
        tit = set(sorted(self.rosters[B], key=lambda p: -self.resto(p, "perc"))[:10])
        Dv = 0.0
        for p in t.recibir:
            if p in tit:
                sin = [q for q in self.rosters[B] if q != p]
                Dv += float((lam * (antes_v - self.vector(sin, "perc"))).sum())
        D = P.get("sesgo_kappa", 0.3) * Dv
        Q = P.get("sesgo_eta", 5.0) * abs(len(t.dar) - len(t.recibir))
        return {"total": urg + A - D - Q, "urg": urg, "A": A, "D": D, "Q": Q, "rho": rho,
                "bajas": bajas, "dv": Dv}

    # ------------------------------------------------------------------ evaluación completa
    def evaluar(self, tratos: list[Trato]) -> dict:
        errores = self.validar(tratos)
        if errores:
            return {"valido": False, "errores": errores}
        lam = self.params.get("lambda", 2.0)
        por = []
        for j, t in enumerate(tratos):
            otros = [p for k, o in enumerate(tratos) if k != j for p in o.dar]
            por.append({"trato": t, "ga": self.ganancia_a([t], protegidos=otros),
                        "gb": self.ganancia_b(t), "gh": self.ghat_b(t)})
        ambos = self.ganancia_a(tratos) if len(tratos) == 2 else None
        Pn = max(0.0, -ambos["gw"]) if ambos else 0.0
        f1 = sum(x["ga"]["gw"] for x in por) - lam * Pn
        f2 = min(x["gh"]["total"] for x in por)
        cv = sum(viol(x["ga"]["gw"]) for x in por) + viol(f2)
        return {"valido": True, "f1": f1, "f2": f2, "cv": cv, "factible": cv == 0, "P": Pn,
                "ambos": ambos, "por_trato": por, "lambda": lam, "alpha_p": self.alpha_p,
                "alpha_n": self.alpha_n, "semanas": sorted(set(self.sem_act.tolist()))}

    def evaluar_rapido(self, tratos: list[Trato]) -> tuple[float, float, float]:
        """Solo (f1, f2, CV), para el algoritmo genético."""
        lam = self.params.get("lambda", 2.0)
        G, R = [], []
        for j, t in enumerate(tratos):
            otros = tuple(sorted(p for k, o in enumerate(tratos) if k != j for p in o.dar))
            G.append(self._ga_cache(t, otros))
            R.append(self._gh_cache(t))
        Pn = max(0.0, -self.ganancia_a(tratos)["gw"]) if len(tratos) == 2 else 0.0
        f1 = sum(G) - lam * Pn
        f2 = min(R)
        return f1, f2, sum(viol(g) for g in G) + viol(f2)

    def _ga_cache(self, t, otros):
        k = ("ga", t, otros)
        if k not in self._cache_vec:
            self._cache_vec[k] = self.ganancia_a([t], protegidos=otros)["gw"]
        return self._cache_vec[k]

    def _gh_cache(self, t):
        k = ("gh", t)
        if k not in self._cache_vec:
            self._cache_vec[k] = self.ghat_b(t)["total"]
        return self._cache_vec[k]

    def gb_cache(self, t):
        k = ("gb", t)
        if k not in self._cache_vec:
            self._cache_vec[k] = self.ganancia_b(t)["g"]
        return self._cache_vec[k]
