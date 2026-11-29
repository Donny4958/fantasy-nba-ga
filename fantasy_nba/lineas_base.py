"""Líneas base de la ficha (casilla 7). La aleatoria está en ag.py (algoritmo="aleatorio").

voraz        Tabla de valor de intercambio: cada jugador vale lo mismo siempre (sus puntos
             esperados de w_c al final). Para cada rival se toma el trato más "justo" según la
             tabla (diferencia ≥ 0 para el rival y lo más cercana a 0) y se proponen los 2 mejores
             con rivales distintos. Para darle un frente, se evalúan también las demás parejas
             y los tratos sueltos de esos candidatos.

ga_articulo  GA de Parshall, Ali y Zimmerman (2025): UN trato, costo escalar
             c = −(α·g_a^w + β·g_b − γ·|g_a^w − g_b|), α = β = 1, γ = 0.25, con g_a > 0 y g_b > 0.
             Población 100, élite 15 + 2 por rival, 6 mutaciones con probabilidades
             [0.2, 0.16 x 5], filtro 0.3. Su población final se califica con nuestros f1 y f2.
"""
from __future__ import annotations

import itertools
import random
import time

import numpy as np

import ag
from motor import Trato


def _subconjuntos(n: int, m: int = 3):
    return [c for k in range(1, m + 1) for c in itertools.combinations(range(1, n + 1), k)]


def _archivo(pr: ag.Problema, candidatos: list[list]) -> list[ag.Individuo]:
    inds = []
    for genes in candidatos:
        ind = ag.Individuo(list(genes) + [None] * (ag.CASILLAS - len(genes)))
        pr.evaluar(ind)
        inds.append(ind)
    fact = [p for p in inds if p.cv == 0]
    return [p for p in fact if not any(ag.domina(q, p) for q in fact)], inds


# =================================================================== voraz
def voraz(liga, k_por_rival: int = 1) -> dict:
    t0 = time.time()
    pr = ag.Problema(liga)
    nos = liga.rosters[liga.nuestro]
    V = {p: liga.resto(p) for r in liga.rosters.values() for p in r}
    subs_a = _subconjuntos(len(nos))
    va = np.array([sum(V[nos[k - 1]] for k in s) for s in subs_a])
    cand = []
    for b in pr.rivales:
        rb = liga.rosters[b]
        subs_b = _subconjuntos(len(rb))
        vb = np.array([sum(V[rb[k - 1]] for k in s) for s in subs_b])
        dif = va[:, None] - vb[None, :]                    # lo que el rival gana según la tabla
        tam = np.array([len(s) for s in subs_a])[:, None] + np.array([len(s) for s in subs_b])[None, :]
        dif_ok = np.where(dif >= 0, dif, np.inf)
        orden = np.lexsort((tam.ravel(), dif_ok.ravel()))[:k_por_rival]
        for o in orden:
            i, j = divmod(int(o), len(subs_b))
            if np.isfinite(dif_ok[i, j]):
                cand.append((float(-dif[i, j]), (b, subs_a[i], subs_b[j])))
    cand.sort(key=lambda x: -x[0])
    tratos = [c[1] for c in cand]
    soluciones = [[t] for t in tratos]
    for t1, t2 in itertools.combinations(tratos, 2):
        if t1[0] != t2[0] and not set(t1[1]) & set(t2[1]):
            soluciones.append([t1, t2])
    frente, todos = _archivo(pr, soluciones)
    # la propuesta "oficial" de la heurística: los 2 primeros compatibles
    propuesta = next((s for s in soluciones if len(s) == 2), soluciones[0])
    return {"frente": frente, "evaluaciones": pr.evaluaciones, "segundos": round(time.time() - t0, 2),
            "propuesta": propuesta,
            "bitacora": [ag.metricas(todos, 0, pr, t0)]}


# =================================================================== GA del artículo
def ga_articulo(liga, semilla: int = 1, presupuesto: int = 50000, alpha=1.0, beta=1.0, gamma=0.25,
                n_pob: int = 100, elite: int = 15, filtro: float = 0.3) -> dict:
    t0 = time.time()
    rng = random.Random(semilla)
    pr = ag.Problema(liga)
    nos = liga.nuestro
    R = liga.rosters
    evaluados: dict = {}

    def costo(t):
        k = (t[0], t[1], t[2])
        if k not in evaluados:
            tr = Trato(t[0], tuple(R[nos][x - 1] for x in t[1]), tuple(R[t[0]][x - 1] for x in t[2]))
            ga_ = liga.ganancia_a([tr])
            gb = liga.gb_cache(tr)
            if ga_["g"] > 0 and gb > 0:
                evaluados[k] = -(alpha * ga_["gw"] + beta * gb - gamma * abs(ga_["gw"] - gb))
            else:
                evaluados[k] = 1e9
        return evaluados[k]

    def norm(b, pa, pb):
        return (b, tuple(sorted(set(pa)))[:3], tuple(sorted(set(pb)))[:3])

    n_a = len(R[nos])
    # inicio: todos los 1 x 1 con ganancia para los dos
    pob = []
    for b in pr.rivales:
        for x in range(1, n_a + 1):
            for y in range(1, len(R[b]) + 1):
                t = (b, (x,), (y,))
                if costo(t) < 1e9:
                    pob.append(t)
    while len(pob) < n_pob:
        b = rng.choice(pr.rivales)
        pob.append(norm(b, rng.sample(range(1, n_a + 1), rng.randint(1, 3)),
                        rng.sample(range(1, len(R[b]) + 1), rng.randint(1, 3))))
    pob = sorted(set(pob), key=costo)[:max(n_pob, len(pob))]

    def mutar(t):
        b, pa, pb = t
        op = rng.choices(range(6), weights=[0.2, 0.16, 0.16, 0.16, 0.16, 0.16])[0]
        pa, pb = list(pa), list(pb)
        if op == 1:                                     # agregar o quitar jugador
            lado, tope = (pa, n_a) if rng.random() < 0.5 else (pb, len(R[b]))
            if len(lado) > 1 and (len(lado) == 3 or rng.random() < 0.5):
                lado.pop(rng.randrange(len(lado)))
            else:
                lado.append(rng.randint(1, tope))
        elif op in (2, 4):                              # combinar / agregar de otro trato (mismo rival)
            otros = [o for o in pob if o[0] == b and o != t]
            if otros:
                o = rng.choice(otros)
                if op == 2:
                    pa, pb = list(set(pa) | set(o[1])), list(set(pb) | set(o[2]))
                    pa, pb = rng.sample(pa, min(3, len(pa))), rng.sample(pb, min(3, len(pb)))
                else:
                    if rng.random() < 0.5 and len(set(pa) | set(o[1])) > len(pa) and len(pa) < 3:
                        pa.append(rng.choice([x for x in o[1] if x not in pa]))
                    elif len(set(pb) | set(o[2])) > len(pb) and len(pb) < 3:
                        pb.append(rng.choice([x for x in o[2] if x not in pb]))
        elif op == 3:                                   # cambiar un jugador
            if rng.random() < 0.5:
                pa[rng.randrange(len(pa))] = rng.randint(1, n_a)
            else:
                pb[rng.randrange(len(pb))] = rng.randint(1, len(R[b]))
        elif op == 5:                                   # trato nuevo con otro rival
            b = rng.choice(pr.rivales)
            pa = rng.sample(range(1, n_a + 1), rng.randint(1, 3))
            pb = rng.sample(range(1, len(R[b]) + 1), rng.randint(1, 3))
        return norm(b, pa, pb)

    gen = 0
    while len(evaluados) < presupuesto and gen < 100000:
        gen += 1
        orden = sorted(pob, key=costo)
        eli = orden[:elite]
        for b in pr.rivales:
            eli += [t for t in orden if t[0] == b][:2]
        hijos = [mutar(t) for t in pob]
        todos = list(dict.fromkeys(eli + pob + hijos))
        for t in todos:
            costo(t)
            if len(evaluados) >= presupuesto:
                break
        todos = [t for t in todos if t in evaluados]
        corte = float(np.median([costo(t) for t in todos]))
        todos = [t for t in todos if costo(t) <= corte or rng.random() < filtro]
        pob = sorted(set(todos) | set(eli), key=costo)[:n_pob]

    # calificar con nuestros objetivos (cada trato del artículo es una solución de 1 trato)
    finales = [t for t in sorted(pob, key=costo) if costo(t) < 1e9]
    frente, todos_ind = _archivo(pr, [[t] for t in finales])
    return {"frente": frente, "evaluaciones": len(evaluados), "segundos": round(time.time() - t0, 2),
            "generaciones": gen, "mejor_costo": min((costo(t) for t in pob), default=None),
            "bitacora": [ag.metricas(todos_ind or [ag.Individuo([None, None], cv=1)], gen, pr, t0)]}
