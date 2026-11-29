"""Calculadora para revisar a mano las corridas del AG (versión de la ficha final).

    python app.py            # con SQL Server
    python app.py --demo     # datos inventados

Módulos:
    /equipos      cada equipo con sus jugadores numerados 1..13 (el número es el que va en la solución)
    /calculadora  escribes la solución y muestra fórmula -> fórmula con datos -> resultado
    /sorteo       generación 0 paso a paso        /resultados  experimentos        /guia  cómo calcular

Ligas: 1..5 = ligas simuladas del experimento (draft con semilla k); 0 = la guardada en la base.
Codificación: 1 o 2 tratos τ_j = (B_j, P_a^j, P_b^j) con rivales distintos (ADR-008).
"""
from __future__ import annotations

import os
import sys

from flask import Flask, redirect, render_template, request

import datos
from motor import Trato

DEMO = "--demo" in sys.argv or os.getenv("FNBA_DEMO") == "1"
app = Flask(__name__)
_LIGAS: dict = {}
LIGA = None
LIGA_K = 1
OPCIONES_LIGA = ([] if DEMO else [(0, "Liga guardada en la base")]) + [(k, f"Liga simulada {k}") for k in range(1, 6)]


def obtener_liga(k: int):
    if k not in _LIGAS:
        _LIGAS[k] = datos.liga(k, demo=DEMO)
    return _LIGAS[k]


@app.before_request
def _elegir_liga():
    global LIGA, LIGA_K
    try:
        k = int(request.args.get("liga", LIGA_K))
    except ValueError:
        k = 1
    if k not in [o[0] for o in OPCIONES_LIGA]:
        k = 1
    LIGA_K, LIGA = k, obtener_liga(k)


@app.context_processor
def _ctx():
    return {"liga_k": LIGA_K, "opciones_liga": OPCIONES_LIGA}


# ------------------------------------------------------------------ utilidades
def n(x: float, d: int = 1) -> str:
    """Número con signo, y entre paréntesis si es negativo (para sustituir en fórmulas)."""
    x = round(float(x), d)
    s = f"{abs(x):.{d}f}"
    return f"(−{s})" if x < 0 else s


def nf(x: float, d: int = 1) -> str:
    """Número final (sin paréntesis)."""
    x = round(float(x), d)
    return f"−{abs(x):.{d}f}" if x < 0 else f"{x:.{d}f}"


def jugador(equipo: int, num: int) -> int:
    return LIGA.rosters[equipo][num - 1]


def num_de(pid: int) -> str:
    for e, r in LIGA.rosters.items():
        if pid in r:
            return str(r.index(pid) + 1)
    return "?"


def nombre(pid: int) -> str:
    return LIGA.jugadores[pid]["nombre"]


def lista_numeros(txt: str) -> list[int]:
    return [int(x) for x in txt.replace(" ", "").split(",") if x]


# ------------------------------------------------------------------ módulos
@app.get("/")
def inicio():
    return redirect("/equipos")


@app.get("/equipos")
def equipos():
    eqs = [{"id": e, "nombre": LIGA.equipos[e], "nuestro": e == LIGA.nuestro,
            "jugadores": [(i + 1, nombre(p)) for i, p in enumerate(LIGA.rosters[e])]}
           for e in LIGA.equipos]
    return render_template("equipos.html", equipos=eqs, demo=DEMO)


@app.get("/sorteo")
def sorteo_pag():
    import sorteo
    try:
        semilla = min(100, max(1, int(request.args.get("semilla", 1))))
        n_ind = min(8, max(1, int(request.args.get("n", 4))))
    except ValueError:
        semilla, n_ind = 1, 4
    return render_template("sorteo.html", semilla=semilla, n=n_ind,
                           datos=sorteo.generar(semilla, n_ind), demo=DEMO)


@app.get("/resultados")
def resultados():
    import csv
    import json
    from pathlib import Path
    raiz = Path(__file__).with_name("resultados")
    carpetas = sorted([p.name for p in raiz.iterdir() if (p / "config.json").exists()], reverse=True) if raiz.exists() else []
    if not carpetas:
        return render_template("resultados.html", carpetas=[], demo=DEMO)
    carpeta = request.args.get("carpeta", carpetas[0])
    d = raiz / carpeta

    def leer(nombre):
        f = d / nombre
        if not f.exists():
            return []
        with f.open(encoding="utf-8-sig") as fh:
            return list(csv.DictReader(fh))

    conf = json.loads((d / "config.json").read_text(encoding="utf-8"))
    estad = leer("estadistica.csv")
    configs = list(conf["configs"])
    config = request.args.get("config", configs[0])
    gens = [g for g in leer("generaciones.csv") if g["config"] == config]
    fr = [f for f in leer("frentes.csv") if f["config"] == config and f["algoritmo"] == "nsga2"]
    # no dominados entre todas las semillas
    pts = [(float(f["f1"]), float(f["f2"]), f) for f in fr]
    nd, vistos = [], set()
    for f1, f2, f in sorted(pts, key=lambda t: (-t[0], -t[1])):
        if not any(g1 >= f1 and g2 >= f2 and (g1 > f1 or g2 > f2) for g1, g2, _ in pts) and f["tratos"] not in vistos:
            vistos.add(f["tratos"])
            nd.append(f)
    return render_template("resultados.html", carpetas=carpetas, carpeta=carpeta, conf=conf, estad=estad,
                           configs=configs, config=config, gens=gens, frente=fr, nd=nd, demo=DEMO,
                           sens=leer("sensibilidad.csv"))


@app.get("/guia")
def guia():
    return render_template("guia.html", demo=DEMO)


@app.get("/calculadora")
def calculadora():
    a = request.args
    P = LIGA.params
    form = {"w_c": a.get("w_c", str(int(P.get("w_c", 3)))),
            "alpha_p": a.get("alpha_p", str(P.get("alpha_p", 1.2))),
            "lambda": a.get("lambda", str(P.get("lambda", 2)))}
    form["tratos"] = [{"b": a.get(f"b{j}", ""), "dar": a.get(f"dar{j}", ""), "rec": a.get(f"rec{j}", "")}
                      for j in (1, 2)]
    pasos, errores = None, []
    if any(t["b"] for t in form["tratos"]):
        try:
            LIGA.reconfigurar(w_c=int(form["w_c"]), alpha_p=float(form["alpha_p"]),
                              **{"lambda": float(form["lambda"])})
            tratos = []
            for j, t in enumerate(form["tratos"], 1):
                if not t["b"]:
                    continue
                b = int(t["b"])
                if b not in LIGA.rosters:
                    raise ValueError(f"Trato {j}: no existe el equipo {b}.")
                try:
                    dar = tuple(jugador(LIGA.nuestro, k) for k in lista_numeros(t["dar"]))
                    rec = tuple(jugador(b, k) for k in lista_numeros(t["rec"]))
                except IndexError:
                    raise ValueError(f"Trato {j}: algún número de jugador no existe (van de 1 a 13).")
                tratos.append(Trato(b, dar, rec))
            res = LIGA.evaluar(tratos)
            if res["valido"]:
                pasos = construir_pasos(res)
            else:
                errores = res["errores"]
        except ValueError as e:
            errores = [str(e)]
    return render_template("calculadora.html", form=form, pasos=pasos, errores=errores, demo=DEMO)


# ------------------------------------------------------------------ fórmulas
def separa(vec):
    """(Σ fuera de playoffs, Σ en playoffs) de un vector diario."""
    fuera = dentro = 0.0
    for w, x in zip(LIGA.sem_act, vec):
        if int(w) in LIGA.playoff:
            dentro += float(x)
        else:
            fuera += float(x)
    return fuera, dentro


def construir_pasos(res: dict) -> dict:
    P = LIGA.params
    ap, an, lam = res["alpha_p"], res["alpha_n"], res["lambda"]
    sem = res["semanas"]
    n_p = sum(1 for w in sem if w in LIGA.playoff)
    n_n = len(sem) - n_p
    tratos = []
    for j, x in enumerate(res["por_trato"], 1):
        t, ga, gb, gh = x["trato"], x["ga"], x["gb"], x["gh"]
        fuera, dentro = separa(ga["l"])
        antes_s = LIGA.por_semana(LIGA.vector(LIGA.rosters[LIGA.nuestro]))
        l_s = LIGA.por_semana(ga["l"])
        semanas = [{"w": w, "antes": nf(antes_s[w]), "despues": nf(antes_s[w] + l_s[w]), "l": nf(l_s[w]),
                    "alfa": f"{ap if w in LIGA.playoff else an:.3f}", "playoff": w in LIGA.playoff} for w in sem]
        tratos.append({
            "j": j, "b": t.rival, "b_nombre": LIGA.equipos[t.rival],
            "dar": [(num_de(p), nombre(p)) for p in t.dar], "rec": [(num_de(p), nombre(p)) for p in t.recibir],
            "bajas_a": [nombre(p) for p in ga["bajas"]], "bajas_b": [nombre(p) for p in gh["bajas"]],
            "ga_datos": f"{an:.3f}·{n(fuera)} + {ap}·{n(dentro)}", "ga": nf(ga["gw"]), "ga_ok": ga["gw"] > 0,
            "S_a_antes": nf(ga["S_antes"]), "S_a_despues": nf(ga["S_despues"]),
            "gb": nf(gb["g"]),
            "rho": f"{gh['rho']:.2f}", "ultimo": t.rival in LIGA.ultimos4,
            "gh_datos": f"{n(gh['urg'])} + {n(gh['A'])} − {P.get('sesgo_kappa', 0.3):g}·{n(gh['dv'])} − "
                        f"{P.get('sesgo_eta', 5):g}·{abs(len(t.dar) - len(t.recibir))}",
            "gh_datos2": f"{n(gh['urg'])} + {n(gh['A'])} − {n(gh['D'])} − {n(gh['Q'])}",
            "gh": nf(gh["total"]), "gh_ok": gh["total"] > 0, "semanas": semanas,
        })
    ambos = None
    if res["ambos"]:
        fuera, dentro = separa(res["ambos"]["l"])
        ambos = {"datos": f"{an:.3f}·{n(fuera)} + {ap}·{n(dentro)}", "G": nf(res["ambos"]["gw"]),
                 "P": nf(res["P"]), "P_datos": f"max(0, −{n(res['ambos']['gw'])})"}
    gas = [x["ga"]["gw"] for x in res["por_trato"]]
    ghs = [x["gh"]["total"] for x in res["por_trato"]]
    if ambos:
        f1_datos = f"{' + '.join(n(g) for g in gas)} − {lam:g}·{n(res['P'])}"
    else:
        f1_datos = n(gas[0])
    viol = lambda x: f"viol({n(x)})"
    return {
        "alpha": {"datos": f"({n_p} + {n_n} − {ap}·{n_p}) / {n_n}" if n_n else "—", "valor": f"{an:.3f}",
                  "n_p": n_p, "n_n": n_n, "w_c": sem[0], "ult": sem[-1],
                  "playoff": ", ".join(str(w) for w in sem if w in LIGA.playoff),
                  "ultimos4": ", ".join(str(e) for e in sorted(LIGA.ultimos4)),
                  "theta": {k: P.get(k) for k in ("sesgo_r", "sesgo_rho", "sesgo_rho_ult", "sesgo_kappa",
                                                  "sesgo_eta", "sesgo_a")}},
        "tratos": tratos, "ambos": ambos, "lambda": f"{lam:g}",
        "f1": {"datos": f1_datos, "valor": nf(res["f1"])},
        "f2": {"datos": f"min({', '.join(n(g) for g in ghs)})", "valor": nf(res["f2"])},
        "cv": {"datos": " + ".join([viol(g) for g in gas] + [viol(res["f2"])]), "valor": nf(res["cv"], 3)},
        "factible": res["factible"],
    }


if __name__ == "__main__":
    app.run(debug=False, threaded=False, port=int(os.getenv("PORT", 5000)))
