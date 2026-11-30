"""Figuras 16:9 para la presentación final (una idea por figura, letra grande).

    python figuras_presentacion.py resultados/20261129_021021_ficha

Lee resultados/<fecha>_ficha y docs/analisis/ (correr antes analisis.py) y escribe en
docs/presentacion/.
"""
from __future__ import annotations

import csv
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from analisis import COLOR, NOMBRE, leer, no_dominados

TXT, TXT2, GRIS = "#191919", "#666666", "#bbbbbb"
plt.rcParams.update({"font.size": 16, "axes.edgecolor": "#cccccc", "axes.labelcolor": TXT, "xtick.color": TXT2,
                     "ytick.color": TXT2, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#eeeeee", "figure.dpi": 160, "axes.titlesize": 20, "axes.titleweight": "bold",
                     "axes.titlecolor": TXT, "axes.titlelocation": "left", "axes.titlepad": 14})
TAM = (12, 6.75)


def guardar(fig, out, nombre):
    fig.tight_layout()
    fig.savefig(out / nombre)
    plt.close(fig)


def main(carpeta):
    C = Path(carpeta)
    base = Path(__file__).parent
    A = base / "docs" / "analisis"
    out = base / "docs" / "presentacion"
    out.mkdir(parents=True, exist_ok=True)
    R = leer(C / "resumen.csv")
    Fr = leer(C / "frentes.csv")
    S = leer(C / "sensibilidad.csv")
    N = json.load(open(A / "numeros.json", encoding="utf-8"))
    ligas = sorted({r["liga"] for r in R}, key=int)

    # 1 · hipervolumen mediano por método y liga
    fig, ax = plt.subplots(figsize=TAM)
    algs = ["nsga2", "aleatorio", "ga_articulo", "voraz"]
    x = np.arange(len(ligas))
    w = 0.2
    for i, a in enumerate(algs):
        med = [st.median([float(r["hipervolumen"]) for r in R if r["liga"] == k and r["algoritmo"] == a]) / 1000
               for k in ligas]
        ax.bar(x + (i - 1.5) * w, med, w * 0.92, color=COLOR[a], label=NOMBRE[a])
        if a == "nsga2":
            for xi, m in zip(x, med):
                ax.text(xi - 1.5 * w, m + 15, f"{m:,.0f}", ha="center", fontsize=12, color=TXT)
    ax.set_xticks(x, [f"Liga {k}" for k in ligas])
    ax.set_ylabel("hipervolumen mediano (miles)")
    ax.legend(frameon=False, ncol=4, loc="upper right", fontsize=13)
    ax.set_title("NSGA-II duplica al aleatorio; las otras dos líneas base casi no puntúan")
    guardar(fig, out, "p1_hipervolumen_por_metodo.png")

    # 2 · convergencia liga 1 con la marca de eficiencia
    G = defaultdict(list)
    with open(C / "generaciones.csv", encoding="utf-8-sig") as f:
        for g in csv.DictReader(f):
            if g["config"] == "liga1" and g["algoritmo"] in ("nsga2", "aleatorio"):
                G[(g["algoritmo"], g["semilla"])].append((int(g["evaluaciones"]), float(g["hipervolumen"])))
    rej = np.linspace(0, 50000, 401)
    curvas = defaultdict(list)
    for (a, s), pts in G.items():
        pts.sort()
        curvas[a].append(np.interp(rej, [p[0] for p in pts], [p[1] for p in pts], left=0))
    fig, ax = plt.subplots(figsize=TAM)
    for a in ("aleatorio", "nsga2"):
        M = np.array(curvas[a]) / 1000
        ax.fill_between(rej / 1000, np.percentile(M, 25, 0), np.percentile(M, 75, 0), color=COLOR[a], alpha=0.18, lw=0)
        ax.plot(rej / 1000, np.median(M, 0), color=COLOR[a], lw=3, label=NOMBRE[a])
    meta = np.median(np.array(curvas["aleatorio"]), 0)[-1] / 1000
    ev = N["eficiencia"]["1"]["eval_nsga2_para_igualar"] / 1000
    ax.axhline(meta, color=GRIS, lw=1.5, ls="--")
    ax.annotate(f"NSGA-II llega aquí con {ev * 1000:,.0f} evaluaciones;\nel aleatorio necesita 50,000",
                xy=(ev, meta), xytext=(18, meta + 140), fontsize=14, color=TXT,
                arrowprops={"arrowstyle": "->", "color": TXT2})
    ax.set_xlabel("evaluaciones (miles)")
    ax.set_ylabel("hipervolumen (miles)")
    ax.legend(frameon=False, loc="lower right")
    ax.set_title("Liga 1: NSGA-II es unas 30 veces más eficiente (mediana e IQR de 30 semillas)")
    guardar(fig, out, "p2_convergencia_liga1.png")

    # 3 · frente de la liga 1 con los casos de estudio
    fig, ax = plt.subplots(figsize=TAM)
    for a in ("aleatorio", "ga_articulo", "voraz", "nsga2"):
        pts = sorted(set(no_dominados([(float(f["f1"]), float(f["f2"])) for f in Fr
                                        if f["config"] == "liga1" and f["algoritmo"] == a])))
        if pts:
            xs, ys = zip(*pts)
            ax.plot(xs, ys, marker="o", ms=7 if a == "nsga2" else 6, lw=2 if a == "nsga2" else 1.2,
                    color=COLOR[a], label=NOMBRE[a], drawstyle="steps-post" if len(pts) > 1 else "default")
    etiquetas = {"mayor_f1": ("«Robo»", (-60, 40)), "rodilla": ("Equilibrado", (150, -90)),
                 "mayor_f2": ("Muy atractivo para el rival", (150, 5))}
    for k, (txt, off) in etiquetas.items():
        c = N["casos"][k]
        ax.annotate(txt, xy=(c["f1"], c["f2"]), xytext=off, textcoords="offset points", fontsize=14, color=TXT,
                    arrowprops={"arrowstyle": "->", "color": TXT2})
    ax.set_xlabel("f₁: lo que ganamos (puntos, semanas 3 a 25)")
    ax.set_ylabel("f₂: lo que cree ganar el rival\nmenos convencido")
    ax.legend(frameon=False, fontsize=13)
    ax.set_title("Liga 1: frente de Pareto al juntar las 30 semillas")
    guardar(fig, out, "p3_frente_liga1.png")

    # 4 · patrones cualitativos
    P = N["patrones"]
    T = leer(A / "tratos_decodificados.csv")
    urg = 100 * st.mean(r["rival_ultimos4"] == "True" for r in T)
    base_urg = 100 * st.mean(len(v["ultimos4"]) / 11 for v in P["por_liga"].values())
    items = [("Damos más fama de la que recibimos", P["pct_tratos_damos_mas_fama"]),
             ("Pedimos al menos un titular del rival", P["pct_con_titular_del_rival"]),
             ("Vendemos jugadores en mejor racha", P["pct_tratos_damos_mas_racha"]),
             (f"El rival va en los 4 últimos (azar: {base_urg:.0f} %)", urg),
             ("Recibimos más puntos totales", P["pct_tratos_recibimos_mas_valor"]),
             ("Recibimos más puntos de playoffs", P["pct_tratos_mas_playoff"])]
    fig, ax = plt.subplots(figsize=TAM)
    y = np.arange(len(items))[::-1]
    v = [i[1] for i in items]
    ax.barh(y, v, color=[COLOR["nsga2"]] * 4 + [GRIS] * 2, height=0.6)
    for yi, vi in zip(y, v):
        ax.text(vi + 1, yi, f"{vi:.0f} %", va="center", fontsize=15, color=TXT)
    ax.set_yticks(y, [i[0] for i in items])
    ax.set_xlim(0, 110)
    ax.set_xlabel(f"% de los {P['tratos_analizados']:,} tratos del frente de NSGA-II")
    ax.grid(axis="y", visible=False)
    ax.set_title("El algoritmo aprendió a usar los sesgos del rival")
    guardar(fig, out, "p4_patrones_sesgos.png")

    # 5 · sensibilidad
    var = [s for s in S if s["variante"] != "base"]
    fig, ax = plt.subplots(figsize=TAM)
    nombres = {"r": "recencia r", "rho": "urgencia ρ", "kappa": "dotación κ", "eta": "cantidad η", "a": "fama a",
               "lambda": "riesgo λ"}
    etiquetas_x, valores, colores = [], [], []
    for s in var:
        p, val = s["variante"].split("=")
        etiquetas_x.append(f"{nombres[p]}\n= {val}")
        rob = float(s["robustez_frente_base_pct"])
        valores.append(rob)
        colores.append(COLOR["aleatorio"] if rob < 50 else (COLOR["voraz"] if rob < 100 else COLOR["nsga2"]))
    ys = np.arange(len(var))[::-1]
    ax.barh(ys, valores, color=colores, height=0.7)
    for yi, vi in zip(ys, valores):
        ax.text(vi + 1, yi, f"{vi:.0f} %", va="center", fontsize=11, color=TXT)
    ax.set_yticks(ys, [e.replace("\n", " ") for e in etiquetas_x], fontsize=11)
    ax.set_xlabel("% del frente base aún aceptable")
    ax.set_xlim(0, 112)
    ax.grid(axis="y", visible=False)
    ax.set_title("Si el rival no tiene esos sesgos, muchas soluciones dejan de servir")
    guardar(fig, out, "p5_sensibilidad.png")
    print("Listo:", sorted(p.name for p in out.glob("p*.png")))
    print(f"urgencia: {urg:.1f} % de tratos con rivales de los 4 últimos (azar {base_urg:.1f} %)")


if __name__ == "__main__":
    main(sys.argv[1])
