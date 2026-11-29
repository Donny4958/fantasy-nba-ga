"""Experimento según la ficha final (ICC390, ADR-008).

    python experimento_final.py                 # todo (usa todos los núcleos menos 1)
    python experimento_final.py --semillas 10   # menos semillas (más rápido)
    python experimento_final.py --horas 3       # se detiene solo; al volver a correr continúa
    python experimento_final.py --demo          # datos inventados

FASE A · Comparación (casilla 7 de la ficha)
    5 ligas simuladas (draft con semillas 1..5) x 30 semillas x 50,000 evaluaciones:
    NSGA-II, búsqueda aleatoria y GA del artículo; la voraz (determinista) una vez por liga.
FASE B · Sensibilidad de θ y λ (liga 1, 5 semillas, 10,000 evaluaciones)
    Se mueve un parámetro a la vez dentro del rango de ADR-007. Además se mide la
    robustez: qué fracción de las soluciones del frente base sigue siendo factible si el
    rival tiene otros sesgos.

Todo queda en resultados/ficha/ (se reanuda) y, al terminar, en resultados/<fecha>_ficha/
para verlo en la app (menú Resultados).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import csv
import itertools
import json
import pickle
import statistics as st
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import ag
import lineas_base as lb
from correr import Bitacora, escribir_csv, mann_whitney

RAIZ = Path(__file__).with_name("resultados")
DIR = RAIZ / "ficha"

LIGAS = [1, 2, 3, 4, 5]
PRESUPUESTO = 50000
AG_PARAMS = {"n": 60, "pc": 0.9, "pm": 0.2, "p_eq": 0.5}    # del ajuste del experimento 2
SENS_SEMILLAS = 5
SENS_PRESUPUESTO = 10000
BASE_THETA = {"sesgo_r": 0.3, "sesgo_rho": 0.05, "sesgo_rho_ult": 0.15, "sesgo_kappa": 0.3,
              "sesgo_eta": 5.0, "sesgo_a": 0.1, "lambda": 2.0}
VARIANTES = {   # un parámetro a la vez, dentro de los rangos de ADR-007
    "r": [0.0, 0.6, 1.0], "rho": [0.0, 0.15, 0.3], "kappa": [0.0, 0.6, 1.0],
    "eta": [0.0, 10.0, 15.0], "a": [0.0, 0.3, 0.5], "lambda": [0.0, 1.0, 3.0],
}
CLAVE = {"r": "sesgo_r", "kappa": "sesgo_kappa", "eta": "sesgo_eta", "a": "sesgo_a", "lambda": "lambda"}

CAMPOS = ["fase", "variante", "liga", "algoritmo", "semilla", "evaluaciones", "hipervolumen", "tam_frente",
          "pct_factibles", "mejor_f1", "mejor_f2", "robustez", "segundos"]


def params_variante(var: str) -> dict:
    p = dict(BASE_THETA)
    if var == "base":
        return p
    nombre, valor = var.split("=")
    valor = float(valor)
    if nombre == "rho":                      # ρ y ρ de los 4 últimos se mueven juntos (ρ_ult = 3ρ)
        p["sesgo_rho"], p["sesgo_rho_ult"] = valor, 3 * valor
    else:
        p[CLAVE[nombre]] = valor
    return p


# ------------------------------------------------------------------ memoria
def memoria_gb() -> tuple[float, float]:
    """(total, disponible) en GB. Windows con ctypes; Linux con /proc/meminfo."""
    try:
        import psutil
        m = psutil.virtual_memory()
        return m.total / 2**30, m.available / 2**30
    except ImportError:
        pass
    if sys.platform == "win32":
        import ctypes

        class MS(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
        m = MS()
        m.dwLength = ctypes.sizeof(MS)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return m.ullTotalPhys / 2**30, m.ullAvailPhys / 2**30
    info = {}
    with open("/proc/meminfo") as f:
        for linea in f:
            k, v = linea.split(":")
            info[k] = float(v.split()[0]) / 2**20
    return info["MemTotal"], info.get("MemAvailable", info["MemFree"])


RESERVA_GB = 4.0          # memoria que se deja libre para Windows y lo demás
MEM_PROCESO_GB = 0.6      # estimado por proceso trabajador (con los topes de caché de motor.py)


# ------------------------------------------------------------------ trabajador
_W = {}


def _iniciar(ruta):
    with open(ruta, "rb") as f:
        _W["datos"], _W["liga0"] = pickle.load(f)


def _liga(k):
    import datos as dm
    if k not in _W:
        _W[k] = dm.liga(k, datos=_W["datos"], liga0=_W["liga0"])
    for j, otra in _W.items():          # solo la liga en uso guarda caché (memoria)
        if isinstance(j, int) and j != k:
            otra._cache_dia.clear()
            otra._cache_vec.clear()
    return _W[k]


def _tarea(t: dict) -> dict:
    L = _liga(t["liga"])
    params = params_variante(t["variante"])
    L.reconfigurar(**params)
    alg = t["algoritmo"]
    if alg == "voraz":
        r = lb.voraz(L, k_por_rival=3)
    elif alg == "ga_articulo":
        r = lb.ga_articulo(L, semilla=t["semilla"], presupuesto=t["presupuesto"])
    else:
        cfg = ag.ConfigAG(n=AG_PARAMS["n"], generaciones=100000, p_cruza=AG_PARAMS["pc"],
                          p_mutacion=AG_PARAMS["pm"], p_equilibrado=AG_PARAMS["p_eq"], semilla=t["semilla"],
                          algoritmo=alg, max_evaluaciones=t["presupuesto"], presupuesto=t["presupuesto"])
        r = ag.correr(L, cfg)
    u = r["bitacora"][-1]
    robustez = None
    if t.get("frente_base"):                 # ¿siguen siendo factibles las soluciones del frente base?
        pr = ag.Problema(L)
        ok = 0
        for g in t["frente_base"]:
            ind = ag.Individuo([(c[0], tuple(c[1]), tuple(c[2])) if c else None for c in g])
            pr.evaluar(ind)
            ok += ind.cv == 0
        robustez = round(100 * ok / len(t["frente_base"]), 1)
    fila = {"fase": t["fase"], "variante": t["variante"], "liga": t["liga"], "algoritmo": alg,
            "semilla": t["semilla"], "evaluaciones": r["evaluaciones"], "hipervolumen": u["hipervolumen"],
            "tam_frente": len(r["frente"]), "pct_factibles": u["pct_factibles"],
            "mejor_f1": max((p.f1 for p in r["frente"]), default=None),
            "mejor_f2": max((p.f2 for p in r["frente"]), default=None),
            "robustez": robustez, "segundos": r["segundos"]}
    url_p = {"w_c": L.params["w_c"], "alpha_p": L.params["alpha_p"], "lambda": params["lambda"]}
    base = {"config": f"liga{t['liga']}" if t["fase"] == "A" else f"sens {t['variante']}",
            "algoritmo": alg, "semilla": t["semilla"]}
    extra = {"generaciones": [{**base, **g} for g in r["bitacora"]],
             "frentes": [{**base, "f1": round(p.f1, 2), "f2": round(p.f2, 2), "tratos": ag.texto(p.genes),
                          "origen": p.origen, "genes": p.genes,
                          "url": ag.url(p.genes, url_p) + f"&liga={t['liga']}"} for p in r["frente"]]}
    return {"fila": fila, "extra": extra}


# ------------------------------------------------------------------ utilidades
def clave(f):
    return (str(f["fase"]), str(f["variante"]), str(f["liga"]), f["algoritmo"], str(f["semilla"]))


def leer():
    ruta = DIR / "corridas.csv"
    if not ruta.exists():
        return []
    with ruta.open(encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def anexar(fila):
    ruta = DIR / "corridas.csv"
    nuevo = not ruta.exists()
    with ruta.open("a", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPOS)
        if nuevo:
            w.writeheader()
        w.writerow({k: fila.get(k) for k in CAMPOS})


def anexar_jsonl(nombre, filas):
    with (DIR / nombre).open("a", encoding="utf-8") as fh:
        for f in filas:
            fh.write(json.dumps(f, ensure_ascii=False) + "\n")


def leer_jsonl(nombre):
    ruta = DIR / nombre
    if not ruta.exists():
        return []
    with ruta.open(encoding="utf-8") as fh:
        return [json.loads(x) for x in fh if x.strip()]


def lote(tareas, hechas, nucleos, ruta, fin, etiqueta):
    """Corre el lote; si Windows mata un proceso (p. ej. por memoria), reinicia con menos núcleos."""
    from concurrent.futures.process import BrokenProcessPool
    for intento in range(6):
        try:
            return _lote(tareas, {clave(f) for f in leer()} | set(hechas), nucleos, ruta, fin, etiqueta)
        except BrokenProcessPool:
            nucleos = max(1, nucleos - 3)
            print(f"\n  Un proceso se cerró de golpe (probablemente por memoria). "
                  f"Sigo con {nucleos} núcleos; lo ya hecho está guardado.", flush=True)
            time.sleep(10)
    return False


def _lote(tareas, hechas, nucleos, ruta, fin, etiqueta):
    pend = [t for t in tareas if clave(t) not in hechas]
    costo = {"aleatorio": 2.2, "nsga2": 1.0, "ga_articulo": 0.8, "voraz": 0.1}
    pend.sort(key=lambda t: -t["presupuesto"] * costo[t["algoritmo"]])
    print(f"\n{etiqueta}: {len(tareas)} corridas, {len(tareas) - len(pend)} ya hechas, {len(pend)} por hacer.",
          flush=True)
    if not pend:
        return True
    t0, n = time.time(), 0
    with ProcessPoolExecutor(max_workers=nucleos, initializer=_iniciar, initargs=(ruta,)) as ex:
        it = iter(pend)
        fut = {ex.submit(_tarea, t): t for t in itertools.islice(it, nucleos * 2)}
        while fut:
            hecho = next(as_completed(list(fut)))
            t = fut.pop(hecho)
            try:
                res = hecho.result()
            except Exception as e:
                import traceback
                print(f"  ERROR en {clave(t)}: {e}\n{traceback.format_exc()}", flush=True)
                res = None
            if res:
                anexar(res["fila"])
                anexar_jsonl("generaciones.jsonl", res["extra"]["generaciones"])
                anexar_jsonl("frentes.jsonl", res["extra"]["frentes"])
                n += 1
                f = res["fila"]
                falta = (time.time() - t0) / n * (len(pend) - n) / 60
                print(f"  [{n}/{len(pend)}] liga {f['liga']} {f['variante']:12s} {f['algoritmo']:11s} sem {f['semilla']:>2} | "
                      f"HV {float(f['hipervolumen']):>14,.1f} | frente {f['tam_frente']:>3} | "
                      f"{f['evaluaciones']} eval | {f['segundos']} s | faltan ~{falta:.0f} min", flush=True)
            if time.time() > fin:
                print("\nSe alcanzó el límite de horas. Lo hecho quedó guardado; vuelve a correr para seguir.")
                ex.shutdown(cancel_futures=True)
                return False
            nxt = next(it, None)
            if nxt:
                # no lanzar otra corrida si queda poca memoria libre
                espera = 0
                while memoria_gb()[1] < RESERVA_GB and fut and espera < 600:
                    if espera == 0:
                        print(f"  (memoria libre {memoria_gb()[1]:.1f} GB < {RESERVA_GB} GB: espero a que termine otra corrida)",
                              flush=True)
                    time.sleep(5)
                    espera += 5
                    terminadas = [f for f in fut if f.done()]
                    if terminadas:
                        break
                fut[ex.submit(_tarea, nxt)] = nxt
    return True


def resumen_fase_a(filas, out):
    algs = ["nsga2", "aleatorio", "ga_articulo", "voraz"]
    estad = []
    for liga in [str(k) for k in LIGAS] + ["todas"]:
        sel = [f for f in filas if f["fase"] == "A" and (liga == "todas" or f["liga"] == liga)]
        if not sel:
            continue
        hv = {a: [float(f["hipervolumen"]) for f in sel if f["algoritmo"] == a] for a in algs}
        fila = {"config": "todas las ligas" if liga == "todas" else f"liga{liga}"}
        for a in algs:
            v = hv[a]
            if v:
                fila[f"hv_{a}_media"] = round(st.mean(v), 2)
                fila[f"hv_{a}_desv"] = round(st.stdev(v), 2) if len(v) > 1 else 0.0
                if a in ("aleatorio", "ga_articulo") and hv["nsga2"]:
                    fila[f"p_nsga2_vs_{a}"] = f"{mann_whitney(hv['nsga2'], v):.2e}"
            fs = [float(f["pct_factibles"]) for f in sel if f["algoritmo"] == a]
            if fs:
                fila[f"factibles_{a}"] = round(st.mean(fs), 1)
        estad.append(fila)
    escribir_csv(out / "estadistica.csv", estad)
    return estad


def resumen_fase_b(filas, out):
    sel = [f for f in filas if f["fase"] == "B"]
    tabla = []
    for var in ["base"] + [f"{k}={v:g}" for k, vs in VARIANTES.items() for v in vs]:
        fs = [f for f in sel if f["variante"] == var]
        if not fs:
            continue
        num = lambda c: [float(f[c]) for f in fs if f[c] not in ("", "None", None)]
        tabla.append({"variante": var, "semillas": len(fs),
                      "hv_media": round(st.mean(num("hipervolumen")), 1),
                      "frente_medio": round(st.mean(num("tam_frente")), 1),
                      "mejor_f1_medio": round(st.mean(num("mejor_f1")), 1) if num("mejor_f1") else "",
                      "mejor_f2_medio": round(st.mean(num("mejor_f2")), 1) if num("mejor_f2") else "",
                      "robustez_frente_base_pct": round(st.mean(num("robustez")), 1) if num("robustez") else ""})
    escribir_csv(out / "sensibilidad.csv", tabla)
    return tabla


# ------------------------------------------------------------------ principal
def main():
    global DIR, SENS_SEMILLAS, SENS_PRESUPUESTO, RESERVA_GB
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--semillas", type=int, default=30)
    ap.add_argument("--presupuesto", type=int, default=PRESUPUESTO)
    ap.add_argument("--horas", type=float, default=24)
    ap.add_argument("--nucleos", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--solo", choices=["A", "B"])
    ap.add_argument("--carpeta", default="ficha", help="subcarpeta de resultados/ para reanudar")
    ap.add_argument("--sens-semillas", type=int, default=5)
    ap.add_argument("--sens-presupuesto", type=int, default=10000)
    ap.add_argument("--reserva-gb", type=float, default=RESERVA_GB, help="memoria a dejar libre")
    a = ap.parse_args()
    DIR = RAIZ / a.carpeta
    RESERVA_GB = a.reserva_gb
    total, libre = memoria_gb()
    por_mem = max(1, int((libre - RESERVA_GB) / MEM_PROCESO_GB))
    if a.nucleos > por_mem:
        a.nucleos = por_mem
    # caché por proceso según la memoria que sobra (más caché = más rápido); se usa el 60 %
    por_proceso = max(0.15, 0.6 * (libre - RESERVA_GB) / a.nucleos)          # GB
    os.environ["FNBA_CACHE_DIA"] = str(int(min(4e6, max(3e5, por_proceso * 0.8 * 2**30 / 250))))
    os.environ["FNBA_CACHE_VEC"] = str(int(min(1e5, max(1.5e4, por_proceso * 0.2 * 2**30 / 2500))))
    SENS_SEMILLAS, SENS_PRESUPUESTO = a.sens_semillas, a.sens_presupuesto

    DIR.mkdir(parents=True, exist_ok=True)
    sys.stdout = Bitacora(DIR / "log.txt", modo="a")
    sys.stdout.f.append(open(Path(__file__).with_name("log_ultimo.txt"), "w", encoding="utf-8"))
    fin = time.time() + a.horas * 3600
    print(f"Memoria: {total:.1f} GB en total, {libre:.1f} GB libres; se reservan {RESERVA_GB:g} GB. "
          f"Caché por proceso: {int(os.environ['FNBA_CACHE_DIA']):,} días / {int(os.environ['FNBA_CACHE_VEC']):,} rosters.")
    print(f"Experimento según la ficha. Inicio {datetime.now():%Y-%m-%d %H:%M}. Núcleos: {a.nucleos}. "
          f"Semillas: {a.semillas}. Presupuesto: {a.presupuesto:,} evaluaciones.")

    import datos as dm
    d, liga0 = dm.datos_demo() if a.demo else dm.cargar_datos_bd()
    print(f"Datos: {len(d.v)} jugadores, {len(d.dias)} días. {d.nota}")
    ruta = str(DIR / "datos.pkl")
    with open(ruta, "wb") as f:
        pickle.dump((d, liga0), f)

    completo = True
    if a.solo != "B":
        tareas = [{"fase": "A", "variante": "base", "liga": k, "algoritmo": alg, "semilla": s,
                   "presupuesto": a.presupuesto}
                  for k in LIGAS for s in range(1, a.semillas + 1) for alg in ("nsga2", "aleatorio", "ga_articulo")]
        tareas += [{"fase": "A", "variante": "base", "liga": k, "algoritmo": "voraz", "semilla": 1,
                    "presupuesto": 0} for k in LIGAS]
        completo = lote(tareas, {clave(f) for f in leer()}, a.nucleos, ruta, fin, "FASE A · comparación")
    if completo and a.solo != "A":
        base = [{"fase": "B", "variante": "base", "liga": 1, "algoritmo": "nsga2", "semilla": s,
                 "presupuesto": SENS_PRESUPUESTO} for s in range(1, SENS_SEMILLAS + 1)]
        completo = lote(base, {clave(f) for f in leer()}, a.nucleos, ruta, fin, "FASE B1 · sensibilidad (base)")
        if completo:
            fb = [f for f in leer_jsonl("frentes.jsonl") if f["config"] == "sens base"]
            # frente base de la fase B (semillas de sensibilidad, presupuesto chico)
            fr_base = {}
            for f in fb:
                fr_base.setdefault(f["semilla"], []).append(f["genes"])
            variantes = [{"fase": "B", "variante": f"{k}={v:g}", "liga": 1, "algoritmo": "nsga2", "semilla": s,
                          "presupuesto": SENS_PRESUPUESTO, "frente_base": fr_base.get(s, [])[:40]}
                         for k, vs in VARIANTES.items() for v in vs for s in range(1, SENS_SEMILLAS + 1)]
            completo = lote(variantes, {clave(f) for f in leer()}, a.nucleos, ruta, fin, "FASE B2 · sensibilidad")

    filas = leer()
    out = RAIZ / f"{datetime.now():%Y%m%d_%H%M%S}_{a.carpeta}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "config.json").write_text(json.dumps({
        "demo": a.demo, "configs": {f"liga{k}": {"draft_semilla": k} for k in LIGAS},
        "semillas": a.semillas, "n": AG_PARAMS["n"], "generaciones": f"hasta {a.presupuesto:,} eval.",
        "p_cruza": AG_PARAMS["pc"], "p_mutacion": AG_PARAMS["pm"], "w_c": d.params.get("w_c"),
        "theta": BASE_THETA, "linea_base": True, "completo": completo}, indent=2), encoding="utf-8")
    escribir_csv(out / "resumen.csv", [f for f in filas if f["fase"] == "A"])
    escribir_csv(out / "generaciones.csv", [g for g in leer_jsonl("generaciones.jsonl")
                                             if not g["config"].startswith("sens")])
    escribir_csv(out / "frentes.csv", [{k: v for k, v in f.items() if k != "genes"}
                                       for f in leer_jsonl("frentes.jsonl") if not f["config"].startswith("sens")])
    estad = resumen_fase_a(filas, out)
    sens = resumen_fase_b(filas, out)
    print("\nFASE A (hipervolumen medio):")
    for e in estad:
        print("  " + " | ".join(f"{k}={v}" for k, v in e.items() if k.startswith(("config", "hv_")) and not k.endswith("desv")))
    if sens:
        print("\nFASE B (sensibilidad):")
        for s in sens:
            print(f"  {s['variante']:12s} frente {s['frente_medio']:>5} | mejor f1 {s['mejor_f1_medio']} | "
                  f"mejor f2 {s['mejor_f2_medio']} | robustez {s['robustez_frente_base_pct']} %")
    print(f"\n{'Terminado' if completo else 'Pausado'} {datetime.now():%Y-%m-%d %H:%M}. Resultados en: {out}")


if __name__ == "__main__":
    main()
