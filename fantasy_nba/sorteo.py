"""Generación 0 al azar, paso por paso (para seguirla a mano).

Cada número aleatorio queda registrado como un "evento", así la página /sorteo
puede mostrarlos uno por uno. Con la misma semilla siempre salen los mismos números.

Orden de los sorteos para cada individuo:
    1. cuántos tratos (1..2)
    2. por cada trato: B (2..12, distinto del otro trato), cuántos damos (1..3), cuántos recibimos (1..3),
       cada jugador que damos (1..13, sin repetir dentro del trato),
       cada jugador que recibimos (1..13, sin repetir dentro del trato)
    3. revisión y reparación (si hace falta, un sorteo más entre los números libres)
"""
from __future__ import annotations

import random

NUM_JUGADORES = 13
RIVALES = list(range(2, 13))


def texto_trato(t) -> str:
    if t is None:
        return "—"
    b, a, r = t
    return f"{b}; {','.join(map(str, a)) or '·'}; {','.join(map(str, r)) or '·'}"


def generar(semilla: int, n: int = 4) -> dict:
    rng = random.Random(semilla)
    eventos = []
    poblacion = [[None, None] for _ in range(n)]

    def foto():
        return [[texto_trato(t) for t in ind] for ind in poblacion]

    def ev(ind, trato, que, rango, valor, nota="", tipo="sorteo"):
        eventos.append({"ind": ind, "trato": trato, "que": que, "rango": rango,
                        "valor": valor, "nota": nota, "tipo": tipo, "tabla": foto()})

    for i in range(n):
        k = rng.randint(1, 2)
        ev(i, None, f"I{i + 1}: ¿cuántos tratos?", "1 a 2", k)
        for j in range(k):
            usados_b = [t[0] for t in poblacion[i] if t is not None]
            libres_b = [x for x in RIVALES if x not in usados_b]
            b = rng.choice(libres_b)
            poblacion[i][j] = [b, [], []]
            ev(i, j, f"τ{j + 1}: rival B", "2 a 12" + (f" sin el {usados_b[0]}" if usados_b else ""), b, f"Equipo {b}")
            na = rng.randint(1, 3)
            ev(i, j, f"τ{j + 1}: ¿cuántos damos?", "1 a 3", na)
            nb = rng.randint(1, 3)
            ev(i, j, f"τ{j + 1}: ¿cuántos recibimos?", "1 a 3", nb)
            for lado, cuantos, nombre in ((1, na, "damos (nuestro)"), (2, nb, f"recibimos (del {b})")):
                for _ in range(cuantos):
                    libres = [x for x in range(1, NUM_JUGADORES + 1) if x not in poblacion[i][j][lado]]
                    x = rng.choice(libres)
                    poblacion[i][j][lado].append(x)
                    poblacion[i][j][lado].sort()
                    ev(i, j, f"τ{j + 1}: jugador que {nombre}", "1 a 13 sin repetir en el trato", x)

        # ---- revisión y reparación (siempre se arregla el trato de más a la derecha)
        reparado = False
        usados = set()
        for j, t in enumerate(poblacion[i]):
            if t is None:
                continue
            for x in list(t[1]):
                if x in usados:
                    libres = sorted(y for y in range(1, NUM_JUGADORES + 1)
                                    if y not in usados and y not in t[1])
                    nuevo = rng.choice(libres)
                    t[1] = sorted([y for y in t[1] if y != x] + [nuevo])
                    reparado = True
                    ev(i, j, f"Reparar τ{j + 1}: nuestro {x} ya se usa en otro trato",
                       "números libres: " + ",".join(map(str, libres)), nuevo,
                       f"{x} → {nuevo}", tipo="reparar")
            usados |= set(t[1])
        pedidos = {}
        for j, t in enumerate(poblacion[i]):
            if t is None:
                continue
            ya = pedidos.setdefault(t[0], set())
            for x in list(t[2]):
                if x in ya:
                    libres = sorted(y for y in range(1, NUM_JUGADORES + 1) if y not in ya and y not in t[2])
                    nuevo = rng.choice(libres)
                    t[2] = sorted([y for y in t[2] if y != x] + [nuevo])
                    reparado = True
                    ev(i, j, f"Reparar τ{j + 1}: ya pedimos el {x} al equipo {t[0]}",
                       "números libres: " + ",".join(map(str, libres)), nuevo,
                       f"{x} → {nuevo}", tipo="reparar")
            ya |= set(t[2])
        ev(i, None, f"I{i + 1}: revisión", "", "✓ válido" + (" (reparado)" if reparado else ""),
           "listo para la calculadora", tipo="fin")

    individuos = []
    for ind in poblacion:
        q = []
        for j, t in enumerate(ind, 1):
            if t:
                q.append(f"b{j}={t[0]}&dar{j}={','.join(map(str, t[1]))}&rec{j}={','.join(map(str, t[2]))}")
        individuos.append({"tratos": [texto_trato(t) for t in ind], "url": "/calculadora?" + "&".join(q)})
    return {"eventos": eventos, "individuos": individuos}
