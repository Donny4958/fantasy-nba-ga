"""Una corrida del NSGA-II mostrando cada generación en pantalla (para el video de ejecución).

    python ejecutar_ag.py                        # liga 1, semilla 1, 50,000 evaluaciones (datos de SQL Server)
    python ejecutar_ag.py --demo                 # liga inventada, sin base de datos ni internet
    python ejecutar_ag.py --liga 2 --semilla 7   # otra liga u otra semilla
    python ejecutar_ag.py --evaluaciones 10000   # corrida más corta

Usa los mismos parámetros que el experimento final (experimento_final.py):
población 60, p_cruza 0.9, p_mutación 0.2, θ y λ de la ficha.
Al final imprime el frente de Pareto y el mejor individuo con los nombres de los jugadores.
"""
from __future__ import annotations

import argparse
import sys
import time
from datetime import datetime

import ag
import datos as dm
from experimento_final import AG_PARAMS, BASE_THETA

try:
    sys.stdout.reconfigure(encoding="utf-8")      # consola de Windows
except Exception:
    pass


def linea(m: dict) -> str:
    return (f"Gen {m['gen']:>4} | eval {m['evaluaciones']:>6,} | HV {m['hipervolumen']:>12,.0f} | "
            f"frente {m['tam_f1']:>3} | mejor f1 {m['mejor_f1']:>8} | mejor f2 {m['mejor_f2']:>8} | "
            f"factibles {m['pct_factibles']:>5}% | {m['segundos']:>7.1f} s")


def describir(L, ind) -> list[str]:
    out = []
    for c in ind.genes:
        if c is None:
            continue
        b, pa, pb = c
        nom = lambda e, k: L.jugadores[L.rosters[e][k - 1]]["nombre"]
        out.append(f"  Trato con {L.equipos.get(b, f'Equipo {b}')} (B = {b})")
        out.append(f"    Doy:     " + ", ".join(f"{nom(L.nuestro, k)} (#{k})" for k in pa))
        out.append(f"    Recibo:  " + ", ".join(f"{nom(b, k)} (#{k})" for k in pb))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--demo", action="store_true", help="liga inventada, sin SQL Server")
    ap.add_argument("--liga", type=int, default=1, help="liga simulada 1..5 (draft con esa semilla)")
    ap.add_argument("--semilla", type=int, default=1)
    ap.add_argument("--evaluaciones", type=int, default=50000)
    ap.add_argument("--cada", type=int, default=10, help="imprimir una de cada N generaciones")
    a = ap.parse_args()

    print("=" * 110)
    print(f"NSGA-II · Intercambios en Fantasy NBA · ICC390      inicio {datetime.now():%Y-%m-%d %H:%M:%S}")
    print("=" * 110)
    t0 = time.time()
    d, liga0 = dm.datos_demo() if a.demo else dm.cargar_datos_bd()
    L = dm.liga(a.liga, datos=d, liga0=liga0)
    L.reconfigurar(**BASE_THETA)
    print(f"Datos: {len(d.v)} jugadores, {len(d.dias)} días ({'DEMO' if a.demo else 'SQL Server'}). "
          f"Liga {a.liga}: {len(L.rosters)} equipos x {len(L.rosters[L.nuestro])} jugadores. "
          f"Carga: {time.time() - t0:.1f} s")
    print(f"Población {AG_PARAMS['n']} · p_cruza {AG_PARAMS['pc']} · p_mutación {AG_PARAMS['pm']} · "
          f"semilla {a.semilla} · presupuesto {a.evaluaciones:,} evaluaciones · λ = {BASE_THETA['lambda']:g}")
    print("f1 = G1 + G2 − λ·P (lo que gano)   ·   f2 = mín(R1, R2) (lo que cree ganar el rival menos convencido)")
    print("-" * 110)

    cfg = ag.ConfigAG(n=AG_PARAMS["n"], generaciones=100000, p_cruza=AG_PARAMS["pc"],
                      p_mutacion=AG_PARAMS["pm"], p_equilibrado=AG_PARAMS["p_eq"], semilla=a.semilla,
                      algoritmo="nsga2", max_evaluaciones=a.evaluaciones, presupuesto=a.evaluaciones)

    def avance(g, m):
        if g <= 10 or g % a.cada == 0:
            print(linea(m), flush=True)

    r = ag.correr(L, cfg, al_avanzar=avance)
    ult = r["bitacora"][-1]
    print("-" * 110)
    print("ÚLTIMA GENERACIÓN")
    print(linea(ult))
    print(f"Terminado: {r['evaluaciones']:,} evaluaciones en {r['segundos']:.1f} s "
          f"({1000 * r['segundos'] / max(1, r['evaluaciones']):.1f} ms por evaluación)")

    fr = r["frente"]
    print("\nFRENTE DE PARETO FINAL "
          f"({len(fr)} soluciones factibles no dominadas; formato: rival; doy; recibo)")
    print(f"  {'f1':>9} {'f2':>9}  tratos")
    for p in fr:
        print(f"  {p.f1:>9.1f} {p.f2:>9.1f}  {ag.texto(p.genes)}")

    if fr:
        mejor = max(fr, key=lambda p: p.f1)
        print("\nMEJOR INDIVIDUO (máximo f1)")
        print(f"  Genes: {ag.texto(mejor.genes)}")
        print(f"  f1 = {mejor.f1:.1f} puntos ganados · f2 = {mejor.f2:.1f} puntos que cree ganar el rival")
        print("\n".join(describir(L, mejor)))
        eq = max(fr, key=lambda p: min(p.f1, p.f2))
        if eq is not mejor:
            print("\nSOLUCIÓN EQUILIBRADA (máximo mín(f1, f2))")
            print(f"  f1 = {eq.f1:.1f} · f2 = {eq.f2:.1f}")
            print("\n".join(describir(L, eq)))
    print("=" * 110)
    print(f"Fin {datetime.now():%Y-%m-%d %H:%M:%S}")


if __name__ == "__main__":
    main()
