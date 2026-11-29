"""Análisis cuantitativo y cualitativo del experimento según la ficha.

    python analisis.py resultados/<fecha>_ficha resultados/ficha/datos.pkl

Escribe en docs/analisis/: figuras PNG, tablas CSV y numeros.json (todas las cifras del informe).
"""
from __future__ import annotations

import csv
import json
import pickle
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import datos as dm
from correr import mann_whitney

ALGS = ["nsga2", "aleatorio", "ga_articulo", "voraz"]
NOMBRE = {"nsga2": "NSGA-II", "aleatorio": "Aleatorio", "ga_articulo": "GA del artículo", "voraz": "Voraz"}
COLOR = {"nsga2": "#257de0", "aleatorio": "#f47230", "ga_articulo": "#00b894", "voraz": "#f2a600"}
TXT, TXT2 = "#191919", "#666666"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#cccccc", "axes.labelcolor": TXT, "xtick.color": TXT2,
                     "ytick.color": TXT2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#eeeeee", "grid.linewidth": 0.8, "figure.dpi": 150})


def leer(ruta):
    with open(ruta, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def a12(x, y):
    """Vargha-Delaney A12: probabilidad de que una corrida de x supere a una de y."""
    g = sum((a > b) + 0.5 * (a == b) for a in x for b in y)
    return g / (len(x) * len(y))


def no_dominados(pts):
    return [p for p in pts if not any(q[0] >= p[0] and q[1] >= p[1] and (q[0] > p[0] or q[1] > p[1]) for q in pts)]


def main(carpeta: str, ruta_datos: str):
    C = Path(carpeta)
    out = Path(__file__).with_name("docs") / "analisis"
    out.mkdir(parents=True, exist_ok=True)
    N = {}                                            # todas las cifras

    R = leer(C / "resumen.csv")
    S = leer(C / "sensibilidad.csv")
    Fr = leer(C / "frentes.csv")
    ligas = sorted({r["liga"] for r in R}, key=int)

    # ================================================= 1. tabla cuantitativa por liga
    filas = []
    for k in ligas + ["todas"]:
        sel = [r for r in R if k == "todas" or r["liga"] == k]
        hv = {a: [float(r["hipervolumen"]) for r in sel if r["algoritmo"] == a] for a in ALGS}
        for a in ALGS:
            v = hv[a]
            if not v:
                continue
            q1, q3 = (np.percentile(v, 25), np.percentile(v, 75)) if len(v) > 1 else (v[0], v[0])
            fila = {"liga": k, "metodo": NOMBRE[a], "corridas": len(v), "media": round(st.mean(v), 1),
                    "desv": round(st.stdev(v), 1) if len(v) > 1 else 0, "mediana": round(st.median(v), 1),
                    "q1": round(q1, 1), "q3": round(q3, 1), "minimo": round(min(v), 1), "maximo": round(max(v), 1)}
            if a != "nsga2":
                fila["A12_nsga2_vs"] = round(a12(hv["nsga2"], v), 3)
                fila["p_nsga2_vs"] = f"{mann_whitney(hv['nsga2'], v):.2e}" if len(v) > 1 else "—"
                fila["razon_medias"] = round(st.mean(hv["nsga2"]) / st.mean(v), 2) if st.mean(v) else "—"
            filas.append(fila)
    with open(out / "tabla_hipervolumen.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in filas for k in r)))
        w.writeheader()
        w.writerows(filas)
    N["tabla"] = filas

    otras = {}
    for a in ALGS:
        rs = [r for r in R if r["algoritmo"] == a]
        num = lambda c: [float(r[c]) for r in rs if r[c] not in ("", "None")]
        otras[a] = {"corridas": len(rs), "frente": round(st.mean(num("tam_frente")), 1),
                    "sin_factibles": sum(1 for r in rs if int(r["tam_frente"]) == 0),
                    "mejor_f1": round(st.mean(num("mejor_f1")), 1) if num("mejor_f1") else None,
                    "mejor_f2": round(st.mean(num("mejor_f2")), 1) if num("mejor_f2") else None,
                    "segundos": round(st.mean(num("segundos")), 0)}
    N["otras"] = otras

    # ================================================= 2. convergencia (HV vs evaluaciones)
    G = defaultdict(list)
    with open(C / "generaciones.csv", encoding="utf-8-sig") as f:
        for g in csv.DictReader(f):
            if g["algoritmo"] in ("nsga2", "aleatorio"):
                G[(g["config"], g["algoritmo"], g["semilla"])].append((int(g["evaluaciones"]), float(g["hipervolumen"])))
    rejilla = np.linspace(0, 50000, 201)
    conv = {}
    for (cfg, alg, sem), pts in G.items():
        pts.sort()
        e, h = np.array([p[0] for p in pts]), np.array([p[1] for p in pts])
        conv.setdefault((cfg, alg), []).append(np.interp(rejilla, e, h, left=0, right=h[-1]))
    fig, ejes = plt.subplots(1, len(ligas), figsize=(3.1 * len(ligas), 3.0), sharey=False)
    eficiencia = {}
    for ax, k in zip(np.atleast_1d(ejes), ligas):
        cfg = f"liga{k}"
        for alg in ("aleatorio", "nsga2"):
            M = np.array(conv.get((cfg, alg), []))
            if not len(M):
                continue
            med, lo, hi = np.median(M, 0), np.percentile(M, 25, 0), np.percentile(M, 75, 0)
            ax.fill_between(rejilla / 1000, lo / 1000, hi / 1000, color=COLOR[alg], alpha=0.18, linewidth=0)
            ax.plot(rejilla / 1000, med / 1000, color=COLOR[alg], linewidth=2, label=NOMBRE[alg])
        ns, al = np.median(conv[(cfg, "nsga2")], 0), np.median(conv[(cfg, "aleatorio")], 0)
        meta = al[-1]
        idx = int(np.argmax(ns >= meta)) if (ns >= meta).any() else None
        eficiencia[k] = {"hv_final_aleatorio": round(float(meta), 1),
                         "eval_nsga2_para_igualar": int(rejilla[idx]) if idx is not None else None}
        ax.set_title(f"Liga {k}", fontsize=10, color=TXT)
        ax.set_xlabel("evaluaciones (miles)")
    np.atleast_1d(ejes)[0].set_ylabel("hipervolumen (miles)")
    np.atleast_1d(ejes)[0].legend(frameon=False, fontsize=9, loc="lower right")
    fig.suptitle("Convergencia: mediana y rango intercuartil de 30 semillas", fontsize=11, color=TXT)
    fig.tight_layout()
    fig.savefig(out / "fig1_convergencia.png")
    plt.close(fig)
    N["eficiencia"] = eficiencia

    # ================================================= 3. caja de HV final por liga
    fig, ejes = plt.subplots(1, len(ligas), figsize=(3.1 * len(ligas), 3.0))
    for ax, k in zip(np.atleast_1d(ejes), ligas):
        datos_caja = [[float(r["hipervolumen"]) / 1000 for r in R if r["liga"] == k and r["algoritmo"] == a]
                      for a in ("nsga2", "aleatorio", "ga_articulo")]
        b = ax.boxplot(datos_caja, widths=0.55, patch_artist=True, medianprops={"color": TXT})
        for caja, a in zip(b["boxes"], ("nsga2", "aleatorio", "ga_articulo")):
            caja.set_facecolor(COLOR[a])
            caja.set_alpha(0.7)
        ax.set_xticks([1, 2, 3], ["NSGA-II", "Aleat.", "GA art."], fontsize=8)
        ax.set_title(f"Liga {k}", fontsize=10, color=TXT)
    np.atleast_1d(ejes)[0].set_ylabel("hipervolumen final (miles)")
    fig.suptitle("Hipervolumen final por método (30 semillas por caja)", fontsize=11, color=TXT)
    fig.tight_layout()
    fig.savefig(out / "fig2_cajas_hipervolumen.png")
    plt.close(fig)

    # ================================================= 4. frentes (liga 1 y todas)
    fig, ejes = plt.subplots(1, len(ligas), figsize=(3.1 * len(ligas), 3.0))
    tam_nd = {}
    for ax, k in zip(np.atleast_1d(ejes), ligas):
        for a in ("aleatorio", "ga_articulo", "voraz", "nsga2"):
            pts = [(float(f["f1"]), float(f["f2"])) for f in Fr if f["config"] == f"liga{k}" and f["algoritmo"] == a]
            nd = sorted(set(no_dominados(pts)))
            tam_nd[(k, a)] = len(nd)
            if nd:
                x, y = zip(*nd)
                ax.plot(x, y, marker="o", markersize=4, linewidth=1.2 if a == "nsga2" else 1, color=COLOR[a],
                        label=NOMBRE[a], drawstyle="steps-post" if len(nd) > 1 else "default")
        ax.set_title(f"Liga {k}", fontsize=10, color=TXT)
        ax.set_xlabel("f₁ (nuestra ganancia)")
    np.atleast_1d(ejes)[0].set_ylabel("f₂ (rival menos convencido)")
    np.atleast_1d(ejes)[0].legend(frameon=False, fontsize=8)
    fig.suptitle("Frentes no dominados al juntar las 30 semillas", fontsize=11, color=TXT)
    fig.tight_layout()
    fig.savefig(out / "fig3_frentes.png")
    plt.close(fig)
    N["frente_global"] = {f"liga{k}_{a}": v for (k, a), v in tam_nd.items()}

    # ================================================= 5. sensibilidad
    base = next(s for s in S if s["variante"] == "base")
    var = [s for s in S if s["variante"] != "base"]
    fig, ax = plt.subplots(figsize=(8.5, 3.2))
    nombres = [s["variante"].replace("rho", "ρ").replace("kappa", "κ").replace("eta", "η").replace("lambda", "λ") for s in var]
    rob = [float(s["robustez_frente_base_pct"]) for s in var]
    ax.bar(range(len(var)), rob, color=COLOR["nsga2"], width=0.65)
    for i, v in enumerate(rob):
        if v < 100:
            ax.text(i, v + 2, f"{v:.0f}", ha="center", fontsize=8, color=TXT)
    ax.set_xticks(range(len(var)), nombres, rotation=45, fontsize=8)
    ax.set_ylabel("% del frente base aún factible")
    ax.set_ylim(0, 110)
    ax.set_title("Robustez del frente base ante otros sesgos del rival (liga 1, 5 semillas)", fontsize=11, color=TXT)
    fig.tight_layout()
    fig.savefig(out / "fig4_sensibilidad.png")
    plt.close(fig)

    # ================================================= 6. cualitativo: decodificar tratos
    d, liga0 = pickle.load(open(ruta_datos, "rb"))
    filas_tr = []
    resumen_q = {}
    for k in ligas:
        L = dm.liga(int(k), datos=d, liga0=liga0)
        nos = L.rosters[L.nuestro]
        act = L.dias_act
        es_p = np.array([int(w) in L.playoff for w in L.sem_act])

        def atrib(p):
            j = d.juega[p][act]
            return {"nombre": d.jugadores[p]["nombre"], "nba": d.jugadores[p]["equipo_nba"],
                    "pos": "/".join(sorted(d.elegible[p])), "pp": d.v[p], "pp15": d.v15[p],
                    "fama_pp": d.fama_pp[p], "partidos": int(j.sum()), "partidos_playoff": int(j[es_p].sum())}
        sols = {}
        for f in Fr:
            if f["config"] == f"liga{k}" and f["algoritmo"] == "nsga2":
                sols.setdefault(f["tratos"], (float(f["f1"]), float(f["f2"])))
        nd = set(no_dominados(list(sols.values())))
        for txt, (f1, f2) in sols.items():
            for parte in txt.split(" | "):
                if parte == "—":
                    continue
                b, pa, pb = parte.split("; ")
                b = int(b)
                dar = [nos[int(x) - 1] for x in pa.split(",")]
                rec = [L.rosters[b][int(x) - 1] for x in pb.split(",")]
                tit = set(sorted(L.rosters[b], key=lambda p: -L.resto(p, "perc"))[:10])
                A = [atrib(p) for p in dar]
                B = [atrib(p) for p in rec]
                filas_tr.append({
                    "liga": k, "solucion": txt, "f1": f1, "f2": f2, "no_dominada_global": (f1, f2) in nd,
                    "rival": b, "rival_ultimos4": b in L.ultimos4, "n_dar": len(dar), "n_rec": len(rec),
                    "dar": "; ".join(f"{x['nombre']} ({x['pos']}, {x['nba']})" for x in A),
                    "recibir": "; ".join(f"{x['nombre']} ({x['pos']}, {x['nba']})" for x in B),
                    "fama_dar": sum(x["fama_pp"] * x["partidos"] for x in A),
                    "fama_rec": sum(x["fama_pp"] * x["partidos"] for x in B),
                    "valor_dar": sum(x["pp"] * x["partidos"] for x in A),
                    "valor_rec": sum(x["pp"] * x["partidos"] for x in B),
                    "playoff_dar": sum(x["pp"] * x["partidos_playoff"] for x in A),
                    "playoff_rec": sum(x["pp"] * x["partidos_playoff"] for x in B),
                    "racha_dar": sum((x["pp15"] - x["pp"]) * x["partidos"] for x in A),
                    "racha_rec": sum((x["pp15"] - x["pp"]) * x["partidos"] for x in B),
                    "titulares_rec": sum(p in tit for p in rec),
                })
        cuenta_riv = Counter(r["rival"] for r in filas_tr if r["liga"] == k)
        resumen_q[k] = {"ultimos4": sorted(L.ultimos4 - {L.nuestro}),
                        "tratos": sum(cuenta_riv.values()),
                        "pct_tratos_con_ultimos4": round(100 * sum(v for b, v in cuenta_riv.items() if b in L.ultimos4)
                                                         / max(1, sum(cuenta_riv.values())), 1),
                        "rivales_mas_frecuentes": cuenta_riv.most_common(3),
                        "nuestro_en_ultimos4": L.nuestro in L.ultimos4}
    with open(out / "tratos_decodificados.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(filas_tr[0].keys()))
        w.writeheader()
        w.writerows(filas_tr)

    def prom(campo, cond=lambda r: True):
        v = [r[campo] for r in filas_tr if cond(r)]
        return round(st.mean(v), 1) if v else None
    patrones = {
        "tratos_analizados": len(filas_tr),
        "fama_dar_menos_rec": prom("fama_dar") - prom("fama_rec"),
        "pct_tratos_damos_mas_fama": round(100 * st.mean(r["fama_dar"] > r["fama_rec"] for r in filas_tr), 1),
        "valor_rec_menos_dar": prom("valor_rec") - prom("valor_dar"),
        "pct_tratos_recibimos_mas_valor": round(100 * st.mean(r["valor_rec"] > r["valor_dar"] for r in filas_tr), 1),
        "playoff_rec_menos_dar": prom("playoff_rec") - prom("playoff_dar"),
        "pct_tratos_mas_playoff": round(100 * st.mean(r["playoff_rec"] > r["playoff_dar"] for r in filas_tr), 1),
        "racha_dar": prom("racha_dar"), "racha_rec": prom("racha_rec"),
        "pct_tratos_damos_mas_racha": round(100 * st.mean(r["racha_dar"] > r["racha_rec"] for r in filas_tr), 1),
        "pct_con_titular_del_rival": round(100 * st.mean(r["titulares_rec"] > 0 for r in filas_tr), 1),
        "tamanos": Counter(f"{r['n_dar']}x{r['n_rec']}" for r in filas_tr).most_common(6),
        "pct_soluciones_2_tratos": round(100 * st.mean(" | —" not in f["tratos"] for f in Fr if f["algoritmo"] == "nsga2"), 1),
        "por_liga": resumen_q,
    }
    N["patrones"] = patrones

    # casos de estudio: liga 1, extremos y rodilla del frente global
    nd1 = sorted({(r["f1"], r["f2"], r["solucion"]) for r in filas_tr if r["liga"] == ligas[0] and r["no_dominada_global"]},
                 key=lambda t: -t[0])
    if nd1:
        f1s, f2s = np.array([t[0] for t in nd1]), np.array([t[1] for t in nd1])
        z = (f1s - f1s.min()) / (np.ptp(f1s) or 1) + (f2s - f2s.min()) / (np.ptp(f2s) or 1)
        casos = {"mayor_f1": nd1[0], "rodilla": nd1[int(np.argmax(z))], "mayor_f2": nd1[-1]}
        N["casos"] = {nom: {"f1": c[0], "f2": c[1], "tratos": [
            {k2: r[k2] for k2 in ("rival", "rival_ultimos4", "dar", "recibir", "fama_dar", "fama_rec", "valor_dar",
                                  "valor_rec", "playoff_dar", "playoff_rec", "racha_dar", "racha_rec", "titulares_rec")}
            for r in filas_tr if r["liga"] == ligas[0] and r["solucion"] == c[2]]} for nom, c in casos.items()}

    with open(out / "numeros.json", "w", encoding="utf-8") as f:
        json.dump(N, f, ensure_ascii=False, indent=1, default=lambda o: round(float(o), 2))
    print(json.dumps({k: N[k] for k in ("otras", "eficiencia", "patrones")}, ensure_ascii=False, indent=1,
                     default=lambda o: round(float(o), 2)))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
