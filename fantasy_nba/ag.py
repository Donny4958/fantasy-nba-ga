"""NSGA-II para el problema de tratos (lo mismo que se hace a mano en la guía).

Individuo = lista de 2 casillas (ADR-008). Cada casilla es None (vacía) o (B, Pa, Pb):
    B   número del rival (2..12)
    Pa  tupla ordenada con números de NUESTROS jugadores (1..13)
    Pb  tupla ordenada con números de jugadores del rival B (1..13)
Son los mismos números del módulo Equipos y de la calculadora.

Ciclo de una generación:
    torneo binario -> cruza (corte entre tratos) -> mutación (6 operadores)
    -> reparación -> evaluación -> P ∪ Q -> frentes + crowding -> N mejores
"""
from __future__ import annotations

import random
import time
from dataclasses import dataclass, field

from motor import Liga, Trato

CASILLAS = 2


# =================================================================== configuración
@dataclass
class ConfigAG:
    n: int = 40                 # tamaño de población
    generaciones: int = 60
    p_cruza: float = 0.9
    p_mutacion: float = 0.3     # por hijo
    semilla: int = 1
    algoritmo: str = "nsga2"    # "nsga2" o "aleatorio" (línea base)
    presupuesto: int | None = None  # evaluaciones distintas para la línea base (None = n·(generaciones+1))
    max_evaluaciones: int | None = None  # si se da, NSGA-II para al llegar aquí (generaciones = tope)
    p_equilibrado: float = 0.5       # fracción de tratos nuevos armados "equilibrados"


@dataclass
class Individuo:
    genes: list
    f1: float = 0.0
    f2: float = 0.0
    cv: float = 0.0
    rango: int = 0
    crowding: float = 0.0
    origen: str = ""

    def clave(self):
        return tuple(self.genes)


# =================================================================== utilidades
def texto(genes) -> str:
    """'4; 2,5; 7 | 9; 11; 3 | —'  (mismo formato que el cuaderno)."""
    return " | ".join("—" if c is None else f"{c[0]}; {','.join(map(str, c[1]))}; {','.join(map(str, c[2]))}"
                      for c in genes)


def url(genes, params: dict) -> str:
    q = [f"w_c={int(params['w_c'])}", f"alpha_p={params['alpha_p']}", f"lambda={params['lambda']}"]
    for j, c in enumerate([c for c in genes if c is not None], 1):
        q.append(f"b{j}={c[0]}&dar{j}={','.join(map(str, c[1]))}&rec{j}={','.join(map(str, c[2]))}")
    return "/calculadora?" + "&".join(q)


class Problema:
    """Envuelve a la Liga: traduce números ↔ jugadores y evalúa con caché."""

    def __init__(self, liga: Liga):
        self.liga = liga
        self.rivales = [e for e in liga.rosters if e != liga.nuestro]
        self.n_nuestro = len(liga.rosters[liga.nuestro])
        self.n_rival = {e: len(liga.rosters[e]) for e in self.rivales}
        self.m = int(liga.params.get("max_jugadores", 3))
        self.cache: dict = {}
        self.evaluaciones = 0
        # proyección restante de cada jugador (para armar tratos "equilibrados")
        self.valor = {p: liga.resto(p) for r in liga.rosters.values() for p in r}

    def v(self, equipo: int, nums) -> float:
        return sum(self.valor[self.liga.rosters[equipo][k - 1]] for k in nums)

    def a_tratos(self, genes) -> list[Trato]:
        L = self.liga
        return [Trato(b, tuple(L.rosters[L.nuestro][k - 1] for k in pa),
                      tuple(L.rosters[b][k - 1] for k in pb))
                for c in genes if c is not None for b, pa, pb in [c]]

    def evaluar(self, ind: Individuo):
        k = ind.clave()
        if k not in self.cache:
            self.cache[k] = self.liga.evaluar_rapido(self.a_tratos(ind.genes))
            self.evaluaciones += 1
        ind.f1, ind.f2, ind.cv = self.cache[k]


# =================================================================== creación y reparación
def trato_aleatorio(pr: Problema, rng: random.Random, prohibidos=(), rivales_usados=()):
    b = rng.choice([e for e in pr.rivales if e not in rivales_usados] or pr.rivales)
    libres = [x for x in range(1, pr.n_nuestro + 1) if x not in prohibidos]
    na = min(rng.randint(1, pr.m), len(libres))
    pa = tuple(sorted(rng.sample(libres, na)))
    pb = tuple(sorted(rng.sample(range(1, pr.n_rival[b] + 1), rng.randint(1, pr.m))))
    return (b, pa, pb)


def trato_equilibrado(pr: Problema, rng: random.Random, prohibidos=(), rivales_usados=(), intentos: int = 25):
    """Trato al azar donde lo que damos y lo que recibimos valen parecido (proyección restante).
    Así es más probable que les convenga a los dos (que sea factible)."""
    b = rng.choice([e for e in pr.rivales if e not in rivales_usados] or pr.rivales)
    libres = [x for x in range(1, pr.n_nuestro + 1) if x not in prohibidos]
    pa = tuple(sorted(rng.sample(libres, min(rng.randint(1, pr.m), len(libres)))))
    return (b, pa, pb_equilibrado(pr, rng, b, pa, intentos))


def pb_equilibrado(pr: Problema, rng: random.Random, b: int, pa, intentos: int = 25):
    """Entre varios P_b al azar, el que más se parece en valor a P_a."""
    meta = pr.v(pr.liga.nuestro, pa)
    nb = rng.randint(1, pr.m)
    mejor, dif = None, float("inf")
    for _ in range(intentos):
        pb = tuple(sorted(rng.sample(range(1, pr.n_rival[b] + 1), nb)))
        d = abs(pr.v(b, pb) - meta)
        if d < dif:
            mejor, dif = pb, d
    return mejor


def individuo_aleatorio(pr: Problema, rng: random.Random, p_equilibrado: float = 0.5) -> Individuo:
    genes = [None] * CASILLAS
    usados: set = set()
    for j in range(rng.randint(1, CASILLAS)):
        hacer = trato_equilibrado if rng.random() < p_equilibrado else trato_aleatorio
        genes[j] = hacer(pr, rng, usados, [c[0] for c in genes if c is not None])
        usados |= set(genes[j][1])
    return Individuo(reparar(pr, genes, rng), origen="inicial")


def reparar(pr: Problema, genes, rng: random.Random) -> list:
    """Reglas de la guía (paso 2). Se arregla siempre el trato de más a la derecha."""
    genes = [None if c is None else (c[0], list(c[1]), list(c[2])) for c in genes]
    usados: set = set()
    pedidos: dict = {}
    for j, c in enumerate(genes):
        if c is None:
            continue
        b, pa, pb = c
        # rivales distintos (ADR-008): si se repite, el segundo trato cambia de rival y sortea Pb
        if b in pedidos:
            b = rng.choice([e for e in pr.rivales if e not in pedidos])
            pb = list(pb_equilibrado(pr, rng, b, [x for x in pa if 1 <= x <= pr.n_nuestro] or [1]))
        # nuestros jugadores: válidos, sin repetir dentro ni entre tratos
        nuevo_pa = []
        for x in pa:
            if not 1 <= x <= pr.n_nuestro or x in usados or x in nuevo_pa:
                libres = [y for y in range(1, pr.n_nuestro + 1) if y not in usados and y not in nuevo_pa]
                if not libres:
                    continue
                x = rng.choice(libres)
            nuevo_pa.append(x)
        # jugadores del rival: válidos, sin repetir con otro trato al mismo rival
        ya = pedidos.setdefault(b, set())
        nuevo_pb = []
        for x in pb:
            if not 1 <= x <= pr.n_rival[b] or x in ya or x in nuevo_pb:
                libres = [y for y in range(1, pr.n_rival[b] + 1) if y not in ya and y not in nuevo_pb]
                if not libres:
                    continue
                x = rng.choice(libres)
            nuevo_pb.append(x)
        nuevo_pa, nuevo_pb = nuevo_pa[:pr.m], nuevo_pb[:pr.m]
        if not nuevo_pa or not nuevo_pb:                 # trato imposible: se desactiva
            genes[j] = None
            continue
        usados |= set(nuevo_pa)
        ya |= set(nuevo_pb)
        genes[j] = (b, tuple(sorted(nuevo_pa)), tuple(sorted(nuevo_pb)))
    if all(c is None for c in genes):
        genes[0] = trato_aleatorio(pr, rng)
    # tratos activos primero y ordenados (forma canónica: el mismo conjunto de tratos
    # escrito en otro orden cuenta como el mismo individuo)
    activos = sorted(c for c in genes if c is not None)
    return activos + [None] * (CASILLAS - len(activos))


# =================================================================== operadores
def cruza(p1: Individuo, p2: Individuo, rng: random.Random):
    """Corte entre tratos (paso 15): nunca dentro de un trato."""
    corte = rng.randint(1, CASILLAS - 1)
    h1 = p1.genes[:corte] + p2.genes[corte:]
    h2 = p2.genes[:corte] + p1.genes[corte:]
    return h1, h2, corte


def mutar(pr: Problema, genes, rng: random.Random):
    """Un operador al azar (paso 16). Regresa (genes, nombre del operador)."""
    genes = [None if c is None else (c[0], list(c[1]), list(c[2])) for c in genes]
    activos = [j for j, c in enumerate(genes) if c is not None]
    vacias = [j for j, c in enumerate(genes) if c is None]
    j = rng.choice(activos)
    b, pa, pb = genes[j]
    op = rng.randint(1, 6)
    if op == 1:                                   # cambiar uno de nuestros jugadores
        pa[rng.randrange(len(pa))] = rng.randint(1, pr.n_nuestro)
    elif op == 2:                                 # cambiar un jugador del rival
        pb[rng.randrange(len(pb))] = rng.randint(1, pr.n_rival[b])
    elif op == 3:                                 # agregar un jugador a un lado
        lado = rng.choice([pa, pb])
        tope = pr.n_nuestro if lado is pa else pr.n_rival[b]
        if len(lado) < pr.m:
            lado.append(rng.randint(1, tope))
    elif op == 4:                                 # quitar un jugador de un lado
        lado = rng.choice([pa, pb])
        if len(lado) > 1:
            lado.pop(rng.randrange(len(lado)))
    elif op == 5:                                 # activar / desactivar una casilla
        if vacias and (len(activos) == 1 or rng.random() < 0.5):
            usados = {x for c in genes if c is not None for x in c[1]}
            genes[vacias[0]] = trato_aleatorio(pr, rng, usados, [c[0] for c in genes if c is not None])
        elif len(activos) > 1:
            genes[j] = None
    else:                                         # cambiar de rival y sortear Pb (equilibrado)
        otros = [c[0] for k, c in enumerate(genes) if c is not None and k != j]
        b = rng.choice([e for e in pr.rivales if e not in otros])
        pb = list(pb_equilibrado(pr, rng, b, [x for x in pa if 1 <= x <= pr.n_nuestro] or [1]))
    if genes[j] is not None and op != 5:
        genes[j] = (b, pa, pb)
    return genes, op


# =================================================================== NSGA-II
def domina(a: Individuo, b: Individuo) -> bool:
    """Dominancia con restricciones de Deb (paso 11)."""
    if a.cv == 0 and b.cv > 0:
        return True
    if a.cv > 0 and b.cv == 0:
        return False
    if a.cv > 0 and b.cv > 0:
        return a.cv < b.cv
    return a.f1 >= b.f1 and a.f2 >= b.f2 and (a.f1 > b.f1 or a.f2 > b.f2)


def frentes(pob: list[Individuo]) -> list[list[Individuo]]:
    """Ordenamiento no dominado rápido (paso 12)."""
    S = [[] for _ in pob]
    n = [0] * len(pob)
    F = [[]]
    for i, p in enumerate(pob):
        for j, q in enumerate(pob):
            if i == j:
                continue
            if domina(p, q):
                S[i].append(j)
            elif domina(q, p):
                n[i] += 1
        if n[i] == 0:
            p.rango = 1
            F[0].append(i)
    k = 0
    while F[k]:
        sig = []
        for i in F[k]:
            for j in S[i]:
                n[j] -= 1
                if n[j] == 0:
                    pob[j].rango = k + 2
                    sig.append(j)
        k += 1
        F.append(sig)
    return [[pob[i] for i in f] for f in F if f]


def crowding(frente: list[Individuo]):
    """Distancia de crowding (paso 13)."""
    for p in frente:
        p.crowding = 0.0
    if len(frente) <= 2:
        for p in frente:
            p.crowding = float("inf")
        return
    for obj in ("f1", "f2"):
        frente.sort(key=lambda p: getattr(p, obj))
        lo, hi = getattr(frente[0], obj), getattr(frente[-1], obj)
        frente[0].crowding = frente[-1].crowding = float("inf")
        if hi == lo:
            continue
        for i in range(1, len(frente) - 1):
            frente[i].crowding += (getattr(frente[i + 1], obj) - getattr(frente[i - 1], obj)) / (hi - lo)


def torneo(pob: list[Individuo], rng: random.Random) -> Individuo:
    """Torneo binario (paso 14): menor rango; empate → mayor crowding; empate → azar."""
    a, b = rng.sample(pob, 2)
    if a.rango != b.rango:
        return a if a.rango < b.rango else b
    if a.crowding != b.crowding:
        return a if a.crowding > b.crowding else b
    return rng.choice([a, b])


def seleccion_ambiental(pob: list[Individuo], n: int) -> list[Individuo]:
    """Reemplazo con elitismo (paso 17)."""
    nueva = []
    for f in frentes(pob):
        crowding(f)
        if len(nueva) + len(f) <= n:
            nueva += f
        else:
            f.sort(key=lambda p: -p.crowding)
            nueva += f[:n - len(nueva)]
            break
    return nueva


# =================================================================== métricas
def hipervolumen(pob: list[Individuo], ref=(0.0, 0.0)) -> float:
    """Área dominada por los factibles no dominados respecto a ref = (0, 0).
    (0,0) = 'ganancia nula para nosotros y para el rival'."""
    pts = sorted({(p.f1, p.f2) for p in pob if p.cv == 0 and p.f1 > ref[0] and p.f2 > ref[1]},
                 key=lambda t: -t[0])
    hv, mejor_f2 = 0.0, ref[1]
    for f1, f2 in pts:
        if f2 > mejor_f2:
            hv += (f1 - ref[0]) * (f2 - mejor_f2)
            mejor_f2 = f2
    return hv


def metricas(pob, gen, pr: Problema, t0) -> dict:
    fact = [p for p in pob if p.cv == 0]
    nd = [p for p in fact if not any(domina(q, p) for q in fact)]   # sin tocar rango/crowding
    return {"gen": gen, "evaluaciones": pr.evaluaciones,
            "hipervolumen": round(hipervolumen(pob), 2),
            "tam_f1": len({(p.f1, p.f2) for p in nd}),
            "pct_factibles": round(100 * len(fact) / len(pob), 1),
            "mejor_f1": round(max((p.f1 for p in fact), default=float("nan")), 2),
            "mejor_f2": round(max((p.f2 for p in fact), default=float("nan")), 2),
            "unicos": round(100 * len({p.clave() for p in pob}) / len(pob), 1),
            "segundos": round(time.time() - t0, 2)}


# =================================================================== ciclo principal
def correr(liga: Liga, cfg: ConfigAG, al_avanzar=None) -> dict:
    rng = random.Random(cfg.semilla)
    pr = Problema(liga)
    t0 = time.time()
    bitacora = []

    nuevo = lambda: individuo_aleatorio(pr, rng, cfg.p_equilibrado)
    P = [nuevo() for _ in range(cfg.n)]
    for p in P:
        pr.evaluar(p)

    if cfg.algoritmo == "aleatorio":
        # línea base: misma cantidad de individuos generados, sin selección ni operadores
        archivo = seleccion_ambiental(P, cfg.n)
        bitacora.append(metricas(archivo, 0, pr, t0))
        tope = cfg.presupuesto or cfg.n * (cfg.generaciones + 1)
        g = 0
        while pr.evaluaciones < tope:
            g += 1
            Q = []
            while len(Q) < cfg.n and pr.evaluaciones < tope:
                q = nuevo()
                pr.evaluar(q)
                Q.append(q)
            archivo = seleccion_ambiental(archivo + Q, cfg.n)
            bitacora.append(metricas(archivo, g, pr, t0))
            if al_avanzar:
                al_avanzar(g, bitacora[-1])
        P = archivo
    else:
        P = seleccion_ambiental(P, cfg.n)          # asigna rango y crowding
        bitacora.append(metricas(P, 0, pr, t0))
        for g in range(1, cfg.generaciones + 1):
            if cfg.max_evaluaciones and pr.evaluaciones >= cfg.max_evaluaciones:
                break
            Q = []
            while len(Q) < cfg.n:
                p1, p2 = torneo(P, rng), torneo(P, rng)
                if rng.random() < cfg.p_cruza:
                    g1, g2, corte = cruza(p1, p2, rng)
                    orig = f"cruza c={corte}"
                else:
                    g1, g2, orig = list(p1.genes), list(p2.genes), "copia"
                for gh in (g1, g2):
                    o = orig
                    gh = reparar(pr, gh, rng)
                    if rng.random() < cfg.p_mutacion:
                        gh, op = mutar(pr, gh, rng)
                        o += f", mut {op}"
                        gh = reparar(pr, gh, rng)
                    Q.append(Individuo(gh, origen=f"g{g}: {o}"))
            Q = Q[:cfg.n]
            for q in Q:
                pr.evaluar(q)
            # sin duplicados exactos en la población combinada (mantiene diversidad)
            vistos, R = set(), []
            for ind in P + Q:
                if ind.clave() not in vistos:
                    vistos.add(ind.clave())
                    R.append(ind)
            if len(R) < cfg.n:
                R = P + Q
            P = seleccion_ambiental(R, cfg.n)
            bitacora.append(metricas(P, g, pr, t0))
            if al_avanzar:
                al_avanzar(g, bitacora[-1])

    fact = [p for p in P if p.cv == 0]
    final, vistos = [], set()
    for p in fact:
        if not any(domina(q, p) for q in fact) and p.clave() not in vistos:
            vistos.add(p.clave())
            final.append(p)
    final.sort(key=lambda p: -p.f1)
    return {"bitacora": bitacora, "frente": final, "poblacion": P,
            "evaluaciones": pr.evaluaciones, "segundos": round(time.time() - t0, 2)}
