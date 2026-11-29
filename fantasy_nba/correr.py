"""Corre los experimentos completos: configuraciones x semillas, NSGA-II vs línea base.

    python correr.py                    # todo, con SQL Server (5 configs x 10 semillas)
    python correr.py --rapido           # prueba corta (3 semillas, N=20, 20 generaciones)
    python correr.py --demo             # liga inventada, sin base de datos
    python correr.py --configs base,playoff_alto --semillas 5 --n 40 --gen 60

Resultados en  resultados/AAAAMMDD_HHMMSS/ :
    generaciones.csv   una fila por generación de cada corrida (hipervolumen, % factibles, ...)
    frentes.csv        soluciones del frente final de cada corrida (con enlace a la calculadora)
    resumen.csv        una fila por corrida
    estadistica.csv    por configuración: NSGA-II vs aleatorio (media, desv., Mann-Whitney)
    config.json        parámetros usados
Se ven en la app:  python app.py  ->  menú "Resultados".
"""
from __future__ import annotations

import argparse
import csv
import json
import statistics as st
import sys
from datetime import datetime
from pathlib import Path

import ag
import datos

# Escenarios del problema (parámetros de la función objetivo).
# Cada uno se corre con NSGA-II y con la línea base aleatoria.
# (λ se deja en 2: en la prueba con datos reales cambiarlo no movió nada porque los
#  tratos factibles casi nunca se estorban entre sí.)
CONFIGS = {
    "base":            {"alpha_p": 1.2, "lambda": 2.0, "w_c": 3},
    "playoff_alto":    {"alpha_p": 1.5, "lambda": 2.0, "w_c": 3},
    "sin_playoff":     {"alpha_p": 1.0, "lambda": 2.0, "w_c": 3},
    "mitad_temporada": {"alpha_p": 1.2, "lambda": 2.0, "w_c": 12},
    "cierre_temporada": {"alpha_p": 1.2, "lambda": 2.0, "w_c": 18},
}


def escribir_csv(ruta: Path, filas: list[dict]):
    if not filas:
        return
    with ruta.open("w", newline="", encoding="utf-8-sig") as f:   # utf-8-sig: Excel lo abre bien
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)


def mann_whitney(a, b):
    try:
        from scipy.stats import mannwhitneyu
        if len(set(a + b)) == 1:
            return 1.0
        return float(mannwhitneyu(a, b, alternative="greater").pvalue)
    except Exception:
        return float("nan")


def guardar_sql(carpeta: str, resumen, generaciones, frentes_f):
    import db
    ddl = """
    IF OBJECT_ID('ag_corridas') IS NULL CREATE TABLE ag_corridas (
        carpeta VARCHAR(20), config VARCHAR(30), algoritmo VARCHAR(12), semilla INT,
        n INT, generaciones INT, evaluaciones INT, hipervolumen FLOAT, tam_frente INT,
        mejor_f1 FLOAT, mejor_f2 FLOAT, segundos FLOAT);
    IF OBJECT_ID('ag_generaciones') IS NULL CREATE TABLE ag_generaciones (
        carpeta VARCHAR(20), config VARCHAR(30), algoritmo VARCHAR(12), semilla INT, gen INT,
        evaluaciones INT, hipervolumen FLOAT, tam_f1 INT, pct_factibles FLOAT,
        mejor_f1 FLOAT, mejor_f2 FLOAT, unicos FLOAT, segundos FLOAT);
    IF OBJECT_ID('ag_frentes') IS NULL CREATE TABLE ag_frentes (
        carpeta VARCHAR(20), config VARCHAR(30), algoritmo VARCHAR(12), semilla INT,
        f1 FLOAT, f2 FLOAT, tratos NVARCHAR(200), origen NVARCHAR(100), url NVARCHAR(400));
    """
    with db.conexion() as cn:
        cur = cn.cursor()
        for sent in ddl.split(";"):
            if sent.strip():
                cur.execute(sent)
        for tabla, filas in (("ag_corridas", resumen), ("ag_generaciones", generaciones),
                             ("ag_frentes", frentes_f)):
            if filas:
                cols = list(filas[0].keys())
                limpio = lambda v: None if isinstance(v, float) and v != v else v   # NaN -> NULL
                db.insertar(cn, tabla, ["carpeta"] + cols,
                            [(carpeta, *[limpio(f[c]) for c in cols]) for f in filas])


class Bitacora:
    """Imprime en pantalla y guarda lo mismo en un archivo (utf-8)."""
    def __init__(self, *rutas, modo: str = "w"):
        self.f = [open(r, modo, encoding="utf-8") for r in rutas]
        self.consola = sys.stdout

    def write(self, t):
        try:
            self.consola.write(t)
        except UnicodeEncodeError:
            self.consola.write(t.encode("ascii", "replace").decode())
        for f in self.f:
            f.write(t)
            f.flush()

    def flush(self):
        self.consola.flush()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--rapido", action="store_true")
    ap.add_argument("--configs", default=",".join(CONFIGS))
    ap.add_argument("--semillas", type=int, default=10)
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--gen", type=int, default=80)
    ap.add_argument("--pc", type=float, default=0.9)
    ap.add_argument("--pm", type=float, default=0.3)
    ap.add_argument("--sin-base", action="store_true", help="no correr la línea base aleatoria")
    ap.add_argument("--sin-sql", action="store_true")
    a = ap.parse_args()
    if a.rapido:
        a.semillas, a.n, a.gen = 3, 20, 20

    liga = datos.generar_demo() if a.demo else datos.cargar_desde_bd()
    w_c = int(liga.params.get("w_c", 3))
    nombres = [c.strip() for c in a.configs.split(",") if c.strip()]
    for c in nombres:
        if c not in CONFIGS:
            sys.exit(f"Configuración desconocida: {c}. Opciones: {', '.join(CONFIGS)}")

    carpeta = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = Path(__file__).with_name("resultados") / carpeta
    out.mkdir(parents=True, exist_ok=True)
    sys.stdout = Bitacora(out / "log.txt", Path(__file__).with_name("log_ultimo.txt"))
    (out / "config.json").write_text(json.dumps({
        "demo": a.demo, "configs": {c: CONFIGS[c] for c in nombres}, "semillas": a.semillas,
        "n": a.n, "generaciones": a.gen, "p_cruza": a.pc, "p_mutacion": a.pm, "w_c": w_c,
        "linea_base": not a.sin_base}, indent=2), encoding="utf-8")

    resumen, generaciones, frentes_f = [], [], []
    total = len(nombres) * a.semillas * (1 if a.sin_base else 2)
    k = 0
    for c in nombres:
        params = {"w_c": w_c, **CONFIGS[c]}
        for s in range(1, a.semillas + 1):
            presupuesto = None
            for alg in (["nsga2"] if a.sin_base else ["nsga2", "aleatorio"]):
                k += 1
                liga.reconfigurar(**params)          # limpia la caché
                cfg = ag.ConfigAG(n=a.n, generaciones=a.gen, p_cruza=a.pc, p_mutacion=a.pm,
                                  semilla=s, algoritmo=alg, presupuesto=presupuesto)
                r = ag.correr(liga, cfg)
                if alg == "nsga2":
                    presupuesto = r["evaluaciones"]   # la base usa las mismas evaluaciones
                u = r["bitacora"][-1]
                print(f"[{k}/{total}] {c:13s} {alg:9s} semilla {s:2d} | HV {u['hipervolumen']:>12,.1f} | "
                      f"frente {len(r['frente']):2d} | factibles {u['pct_factibles']:5.1f}% | "
                      f"{r['evaluaciones']} eval | {r['segundos']} s", flush=True)
                base = {"config": c, "algoritmo": alg, "semilla": s}
                resumen.append({**base, "n": a.n, "generaciones": u["gen"], "evaluaciones": r["evaluaciones"],
                                "hipervolumen": u["hipervolumen"], "tam_frente": len(r["frente"]),
                                "mejor_f1": u["mejor_f1"], "mejor_f2": u["mejor_f2"], "segundos": r["segundos"]})
                generaciones += [{**base, **g} for g in r["bitacora"]]
                frentes_f += [{**base, "f1": round(p.f1, 2), "f2": round(p.f2, 2), "tratos": ag.texto(p.genes),
                               "origen": p.origen, "url": ag.url(p.genes, params)} for p in r["frente"]]

    # ---------------- estadística por configuración
    estad = []
    for c in nombres:
        hv = {alg: [r["hipervolumen"] for r in resumen if r["config"] == c and r["algoritmo"] == alg]
              for alg in ("nsga2", "aleatorio")}
        fila = {"config": c, **CONFIGS[c]}
        for alg, v in hv.items():
            if v:
                fila[f"hv_{alg}_media"] = round(st.mean(v), 2)
                fila[f"hv_{alg}_desv"] = round(st.stdev(v), 2) if len(v) > 1 else 0.0
                fila[f"hv_{alg}_mediana"] = round(st.median(v), 2)
        if hv["aleatorio"]:
            fila["p_mann_whitney"] = round(mann_whitney(hv["nsga2"], hv["aleatorio"]), 5)
            fila["nsga2_mejor"] = "sí" if fila["p_mann_whitney"] < 0.05 else "no significativo"
        estad.append(fila)

    escribir_csv(out / "resumen.csv", resumen)
    escribir_csv(out / "generaciones.csv", generaciones)
    escribir_csv(out / "frentes.csv", frentes_f)
    escribir_csv(out / "estadistica.csv", estad)

    if not a.demo and not a.sin_sql:
        try:
            guardar_sql(carpeta, resumen, generaciones, frentes_f)
            print("Guardado también en SQL Server (tablas ag_corridas, ag_generaciones, ag_frentes).")
        except Exception as e:
            print(f"No se pudo guardar en SQL ({e}); los CSV sí quedaron.")

    print("\nEstadística (hipervolumen final):")
    for f in estad:
        linea = f"  {f['config']:13s} NSGA-II {f.get('hv_nsga2_media', 0):>12,.1f} ± {f.get('hv_nsga2_desv', 0):,.1f}"
        if "hv_aleatorio_media" in f:
            linea += (f" | aleatorio {f['hv_aleatorio_media']:>12,.1f} ± {f['hv_aleatorio_desv']:,.1f}"
                      f" | p = {f['p_mann_whitney']}")
        print(linea)
    print(f"\nResultados en: {out}")


if __name__ == "__main__":
    main()
