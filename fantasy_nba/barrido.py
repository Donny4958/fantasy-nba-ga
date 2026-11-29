"""Barrido largo para dejar la computadora corriendo varias horas.

    python barrido.py                 # fase 1 (ajuste) + fase 2 (final), usa todos los núcleos menos 1
    python barrido.py --horas 6       # se detiene solo después de 6 horas (lo hecho queda guardado)
    python barrido.py --demo          # liga inventada
    python barrido.py --nucleos 4

Se puede interrumpir (cerrar la ventana) y volver a correr: continúa donde se quedó.

FASE 1 · Ajuste de parámetros del algoritmo (configuración "base")
    Prueba todas las combinaciones de N, p_c, p_m y p_equilibrado con el MISMO presupuesto
    de evaluaciones, 10 semillas cada una, y las ordena por hipervolumen promedio.

FASE 2 · Experimento final
    Con la mejor combinación de la fase 1: las 5 configuraciones del problema x 30 semillas,
    NSGA-II contra búsqueda aleatoria con el mismo presupuesto. Se guarda en
    resultados/<fecha>_final/ y se ve en la app (menú Resultados).

Archivos en resultados/barrido/:
    corridas.csv        una fila por corrida terminada (fase 1 y 2)
    ajuste.csv          ranking de combinaciones de la fase 1
    log.txt             lo mismo que sale en pantalla
"""
from __future__ import annotations

import os

# Cada proceso usa 1 hilo de numpy/scipy: con varios procesos en paralelo, dejar que cada uno
# abra muchos hilos solo hace que se estorben entre sí.
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import csv
import itertools
import json
import os
import pickle
import statistics as st
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import ag
from correr import CONFIGS, Bitacora, escribir_csv, mann_whitney

RAIZ = Path(__file__).with_name("resultados")
DIR = RAIZ / "barrido"

# ---------------------------------------------------------------- qué se prueba
REJILLA = {
    "n": [30, 60, 100],
    "pc": [0.7, 0.9],
    "pm": [0.2, 0.4, 0.6],
    "p_eq": [0.0, 0.5, 0.9],
}
SEMILLAS_AJUSTE = 10
PRESUPUESTO_AJUSTE = 3000        # evaluaciones distintas por corrida en la fase 1
SEMILLAS_FINAL = 30
PRESUPUESTO_FINAL = 10000        # evaluaciones distintas por corrida en la fase 2
TOPE_GENERACIONES = 2000         # por si la caché hace que casi no se gasten evaluaciones

CAMPOS = ["fase", "ajuste", "config", "algoritmo", "semilla", "n", "pc", "pm", "p_eq",
          "generaciones", "evaluaciones", "hipervolumen", "tam_frente", "pct_factibles",
          "mejor_f1", "mejor_f2", "segundos"]

# ---------------------------------------------------------------- trabajador (otro proceso)
_LIGA = None


def _iniciar(ruta_pickle: str):
    global _LIGA
    with open(ruta_pickle, "rb") as f:
        _LIGA = pickle.load(f)


def _tarea(t: dict) -> dict:
    params = {"w_c": t["w_c_def"], **CONFIGS[t["config"]]}
    _LIGA.reconfigurar(**params)
    cfg = ag.ConfigAG(n=t["n"], generaciones=TOPE_GENERACIONES, p_cruza=t["pc"], p_mutacion=t["pm"],
                      semilla=t["semilla"], algoritmo=t["algoritmo"], p_equilibrado=t["p_eq"],
                      max_evaluaciones=t["presupuesto"], presupuesto=t["presupuesto"])
    r = ag.correr(_LIGA, cfg)
    u = r["bitacora"][-1]
    fila = {k: t[k] for k in ("fase", "ajuste", "config", "algoritmo", "semilla", "n", "pc", "pm", "p_eq")}
    fila.update({"generaciones": u["gen"], "evaluaciones": r["evaluaciones"], "hipervolumen": u["hipervolumen"],
                 "tam_frente": len(r["frente"]), "pct_factibles": u["pct_factibles"],
                 "mejor_f1": u["mejor_f1"], "mejor_f2": u["mejor_f2"], "segundos": r["segundos"]})
    extra = None
    if t["fase"] == 2:
        base = {"config": t["config"], "algoritmo": t["algoritmo"], "semilla": t["semilla"]}
        extra = {"generaciones": [{**base, **g} for g in r["bitacora"]],
                 "frentes": [{**base, "f1": round(p.f1, 2), "f2": round(p.f2, 2), "tratos": ag.texto(p.genes),
                              "origen": p.origen, "url": ag.url(p.genes, params)} for p in r["frente"]]}
    return {"fila": fila, "extra": extra}


# ---------------------------------------------------------------- utilidades
def clave(f) -> tuple:
    return (str(f["fase"]), str(f["ajuste"]), f["config"], f["algoritmo"], str(f["semilla"]))


def leer_hechas() -> list[dict]:
    ruta = DIR / "corridas.csv"
    if not ruta.exists():
        return []
    with ruta.open(encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def anexar(fila: dict):
    ruta = DIR / "corridas.csv"
    nuevo = not ruta.exists()
    with ruta.open("a", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPOS)
        if nuevo:
            w.writeheader()
        w.writerow({k: fila.get(k) for k in CAMPOS})


def anexar_jsonl(nombre: str, filas: list[dict]):
    with (DIR / nombre).open("a", encoding="utf-8") as fh:
        for f in filas:
            fh.write(json.dumps(f, ensure_ascii=False) + "\n")


def ranking_ajuste(hechas) -> list[dict]:
    grupos: dict = {}
    for f in hechas:
        if str(f["fase"]) == "1":
            grupos.setdefault(f["ajuste"], []).append(f)
    out = []
    for aj, fs in grupos.items():
        hv = [float(f["hipervolumen"]) for f in fs]
        out.append({"ajuste": aj, "n": fs[0]["n"], "pc": fs[0]["pc"], "pm": fs[0]["pm"], "p_eq": fs[0]["p_eq"],
                    "semillas": len(fs), "hv_media": round(st.mean(hv), 2),
                    "hv_desv": round(st.stdev(hv), 2) if len(hv) > 1 else 0,
                    "hv_mediana": round(st.median(hv), 2),
                    "factibles_media": round(st.mean(float(f["pct_factibles"]) for f in fs), 1),
                    "segundos_media": round(st.mean(float(f["segundos"]) for f in fs), 1)})
    out.sort(key=lambda r: -r["hv_media"])
    return out


def correr_lote(tareas, hechas_claves, nucleos, ruta_pickle, fin_hora, etiqueta):
    pendientes = [t for t in tareas if clave(t) not in hechas_claves]
    # las corridas más largas primero, para que al final no quede un solo núcleo trabajando
    costo = lambda t: t["presupuesto"] * (2.2 if t["algoritmo"] == "aleatorio" else 1) * (1 + t["n"] / 200)
    pendientes.sort(key=costo, reverse=True)
    print(f"\n{etiqueta}: {len(tareas)} corridas, {len(tareas) - len(pendientes)} ya hechas, "
          f"{len(pendientes)} por hacer ({nucleos} núcleos).", flush=True)
    if not pendientes:
        return True
    t0, hechas_ahora = time.time(), 0
    with ProcessPoolExecutor(max_workers=nucleos, initializer=_iniciar, initargs=(ruta_pickle,)) as ex:
        futuros = {}
        it = iter(pendientes)
        for t in itertools.islice(it, nucleos * 2):
            futuros[ex.submit(_tarea, t)] = t
        while futuros:
            for fut in as_completed(list(futuros)):
                t = futuros.pop(fut)
                try:
                    res = fut.result()
                except Exception as e:
                    print(f"  ERROR en {clave(t)}: {e}", flush=True)
                    res = None
                if res:
                    anexar(res["fila"])
                    if res["extra"]:
                        anexar_jsonl("final_generaciones.jsonl", res["extra"]["generaciones"])
                        anexar_jsonl("final_frentes.jsonl", res["extra"]["frentes"])
                    hechas_ahora += 1
                    f = res["fila"]
                    rest = (time.time() - t0) / hechas_ahora * (len(pendientes) - hechas_ahora)
                    print(f"  [{hechas_ahora}/{len(pendientes)}] {f['config']:16s} {f['algoritmo']:9s} "
                          f"aj {f['ajuste']:>3} sem {f['semilla']:>2} | HV {float(f['hipervolumen']):>12,.1f} | "
                          f"fact {f['pct_factibles']:>5}% | {f['segundos']} s | faltan ~{rest / 60:.0f} min",
                          flush=True)
                if time.time() > fin_hora:
                    print("\nSe alcanzó el límite de horas. Lo hecho quedó guardado; vuelve a correr para seguir.")
                    ex.shutdown(cancel_futures=True)
                    return False
                nxt = next(it, None)
                if nxt:
                    futuros[ex.submit(_tarea, nxt)] = nxt
                break
    return True


# ---------------------------------------------------------------- principal
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--horas", type=float, default=24)
    ap.add_argument("--nucleos", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--solo-ajuste", action="store_true")
    a = ap.parse_args()

    DIR.mkdir(parents=True, exist_ok=True)
    sys.stdout = Bitacora(DIR / "log.txt", Path(__file__).with_name("log_ultimo.txt"))
    fin_hora = time.time() + a.horas * 3600
    print(f"Barrido iniciado {datetime.now():%Y-%m-%d %H:%M}. Límite: {a.horas} h. Núcleos: {a.nucleos}.")

    import datos
    liga = datos.generar_demo() if a.demo else datos.cargar_desde_bd()
    w_c_def = int(liga.params.get("w_c", 3))
    ruta_pickle = str(DIR / "liga.pkl")
    with open(ruta_pickle, "wb") as f:
        pickle.dump(liga, f)

    hechas = leer_hechas()
    hechas_claves = {clave(f) for f in hechas}

    # ---------------- fase 1
    combos = list(itertools.product(REJILLA["n"], REJILLA["pc"], REJILLA["pm"], REJILLA["p_eq"]))
    tareas1 = [{"fase": 1, "ajuste": i + 1, "config": "base", "algoritmo": "nsga2", "semilla": s,
                "n": n, "pc": pc, "pm": pm, "p_eq": pe, "presupuesto": PRESUPUESTO_AJUSTE, "w_c_def": w_c_def}
               for i, (n, pc, pm, pe) in enumerate(combos) for s in range(1, SEMILLAS_AJUSTE + 1)]
    completo = correr_lote(tareas1, hechas_claves, a.nucleos, ruta_pickle, fin_hora, "FASE 1 · ajuste")
    hechas = leer_hechas()
    rank = ranking_ajuste(hechas)
    escribir_csv(DIR / "ajuste.csv", rank)
    print("\nMejores combinaciones (fase 1):")
    for r in rank[:5]:
        print(f"  #{r['ajuste']:>3}  N={r['n']:>3} pc={r['pc']} pm={r['pm']} p_eq={r['p_eq']}  "
              f"HV {r['hv_media']:,.1f} ± {r['hv_desv']:,.1f}  ({r['semillas']} semillas)")
    if not completo or a.solo_ajuste:
        return

    # ---------------- fase 2
    mejor = rank[0]
    n, pc, pm, pe = int(mejor["n"]), float(mejor["pc"]), float(mejor["pm"]), float(mejor["p_eq"])
    print(f"\nFase 2 con N={n}, pc={pc}, pm={pm}, p_eq={pe}")
    tareas2 = [{"fase": 2, "ajuste": mejor["ajuste"], "config": c, "algoritmo": alg, "semilla": s,
                "n": n, "pc": pc, "pm": pm, "p_eq": pe, "presupuesto": PRESUPUESTO_FINAL, "w_c_def": w_c_def}
               for c in CONFIGS for s in range(1, SEMILLAS_FINAL + 1) for alg in ("nsga2", "aleatorio")]
    completo = correr_lote(tareas2, {clave(f) for f in hechas}, a.nucleos, ruta_pickle, fin_hora, "FASE 2 · final")
    if not completo:
        return

    # ---------------- exportar fase 2 al formato de la página Resultados
    hechas = [f for f in leer_hechas() if str(f["fase"]) == "2"]
    out = RAIZ / f"{datetime.now():%Y%m%d_%H%M%S}_final"
    out.mkdir(parents=True, exist_ok=True)
    (out / "config.json").write_text(json.dumps({
        "demo": a.demo, "configs": CONFIGS, "semillas": SEMILLAS_FINAL, "n": n,
        "generaciones": f"hasta {PRESUPUESTO_FINAL} eval.", "p_cruza": pc, "p_mutacion": pm,
        "p_equilibrado": pe, "w_c": w_c_def, "linea_base": True}, indent=2), encoding="utf-8")

    def jl(nombre):
        with (DIR / nombre).open(encoding="utf-8") as fh:
            return [json.loads(x) for x in fh if x.strip()]

    escribir_csv(out / "resumen.csv", hechas)
    escribir_csv(out / "generaciones.csv", jl("final_generaciones.jsonl"))
    escribir_csv(out / "frentes.csv", jl("final_frentes.jsonl"))
    estad = []
    for c in CONFIGS:
        hv = {alg: [float(f["hipervolumen"]) for f in hechas if f["config"] == c and f["algoritmo"] == alg]
              for alg in ("nsga2", "aleatorio")}
        fila = {"config": c, **CONFIGS[c]}
        for alg, v in hv.items():
            fila[f"hv_{alg}_media"] = round(st.mean(v), 2)
            fila[f"hv_{alg}_desv"] = round(st.stdev(v), 2) if len(v) > 1 else 0
            fila[f"hv_{alg}_mediana"] = round(st.median(v), 2)
        fila["p_mann_whitney"] = round(mann_whitney(hv["nsga2"], hv["aleatorio"]), 6)
        fila["nsga2_mejor"] = "sí" if fila["p_mann_whitney"] < 0.05 else "no significativo"
        estad.append(fila)
        print(f"  {c:16s} NSGA-II {fila['hv_nsga2_media']:>12,.1f} | aleatorio {fila['hv_aleatorio_media']:>12,.1f} "
              f"| p = {fila['p_mann_whitney']}")
    escribir_csv(out / "estadistica.csv", estad)
    print(f"\nTerminado {datetime.now():%Y-%m-%d %H:%M}. Resultados finales en: {out}")


if __name__ == "__main__":
    main()
