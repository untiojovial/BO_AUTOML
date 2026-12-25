"""Auditoría de H2 con código aparte: no importa nada del proyecto, usa otras semillas, otra rejilla de T y otro cálculo de la pérdida.

También repite la prueba del signo contando una sola vez cada grupo de conjuntos del mismo origen.
    TABREPO=carpeta python experiments/f5_independiente.py     # escribe results/f5_independiente.json
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor
from math import comb
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ, D = Path(__file__).resolve().parent.parent, Path(os.environ.get("TABREPO", "."))
REJILLA, BUSQUEDAS, MINIMO = [1, 2, 3, 5, 8, 12, 20, 30, 50, 80, 120, 200, 300, 500, 1000], 300, 2.0**-23
GRUPOS = {"puma": ("puma32H", "puma8NH"), "defectos de software": ("pc3", "mc1", "jm1"), "vuelo F16": ("ailerons", "elevators"), "agnostic": ("ada", "hiva_agnostic"), "sintéticos de Friedman y Breiman": ("fried", "2dplanes", "twonorm"),
          "vivienda": ("house_16H", "houses", "house_sales", "house_prices_nominal")}


def lee(d, parte):
    m = json.loads((D / d / "0/metadata.json").read_text())
    y = pd.read_csv(D / d / "0" / f"label-{parte}.csv.zip").iloc[:, -1].to_numpy()
    return np.fromfile(D / d / "0" / f"pred-{parte}.dat", dtype=m["dtype"]).reshape(m[f"pred_{parte}_shape"]).astype(float), y, m["models"]


def perdida(P, y, tipo, var):
    if tipo == "reg":
        return (P - y) ** 2 / var
    if tipo == "bin":
        return -(y * np.log(np.maximum(P, MINIMO)) + (1 - y) * np.log(np.maximum(1 - P, MINIMO)))
    q = np.maximum(P, 1e-15)
    q = np.take_along_axis(q, np.broadcast_to(y.astype(int)[..., None], (*q.shape[:-1], 1)), -1)[..., 0] / q.sum(-1)
    return -np.log(np.maximum(q, MINIMO))


def conjunto(d):
    P, y, nom = lee(d, "val")
    PT, yt, _ = lee(d, "test")
    fam = np.array([x.split("_")[0] for x in nom])
    ok = ~np.isin(fam, ["FTTransformer", "TabPFN"])
    P, PT, fam = P[ok], PT[ok], fam[ok]
    tipo = "multi" if P.ndim == 3 else "bin" if set(np.unique(y)) <= {0, 1} else "reg"
    if len(y) > 8000:
        s = np.random.default_rng(7).choice(len(y), 8000, replace=False)
        P, y = P[:, s], y[s]
    var = y.var()
    V, r = perdida(P, y, tipo, var), perdida(PT, yt, tipo, var).mean(1)
    f, k = np.unique(fam, return_inverse=True)
    m, o = V.mean(1), np.argsort(V.mean(1))
    ac = np.cumsum((1 / np.bincount(k)[k] / len(f))[o])
    margen = m[o][np.searchsorted(ac, 0.5)] - m[o][np.searchsorted(ac, 0.01)]
    rng = np.random.default_rng(99)
    A, B = np.zeros((BUSQUEDAS, len(REJILLA))), np.zeros(BUSQUEDAS)
    for b in range(BUSQUEDAS):
        v = V[:, rng.choice(len(y), 100, replace=False)].mean(1)
        s = np.array([rng.choice(np.flatnonzero(k == j)) for j in rng.integers(0, len(f), 1000)])
        A[b] = [r[s[:t][np.argmin(v[s[:t]])]] for t in REJILLA]
        u = np.unique(s)
        B[b] = perdida(PT[u[np.argsort(v[u])[:20]]].mean(0), yt, tipo, var).mean()
    return d, {"frente_a_fija": (B.mean() - A.mean(0).min()) / margen, "frente_a_una": (B.mean() - A[:, -1].mean()) / margen}


def signo(x):
    n, g = len(x), int(np.sum(np.array(x) < 0))
    return {"n": n, "gana": g, "mediana": float(np.median(x)), "p_signo": sum(comb(n, i) for i in range(g, n + 1)) / 2**n}


if __name__ == "__main__":
    F = json.loads((RAIZ / "results/f4_confirmacion.json").read_text())["conjuntos"]
    with ProcessPoolExecutor(4) as ex:
        R = dict(ex.map(conjunto, F))
    a = "azar_100_test"
    original = {d: (c[a]["k20"][-1] - min(c[a]["una"])) / c["margen"] for d, c in F.items()}
    dentro = {d: g for g, x in GRUPOS.items() for d in x}
    assert set(dentro) <= set(F)
    grupos = {}
    for d, x in original.items():
        grupos.setdefault(dentro.get(d, d), []).append(x)
    S = {"frente_a_fija": signo([r["frente_a_fija"] for r in R.values()]), "frente_a_una": signo([r["frente_a_una"] for r in R.values()]),
         "mismo_signo_que_el_original": int(sum((R[d]["frente_a_fija"] < 0) == (original[d] < 0) for d in F)),
         "original_por_grupos": signo([np.median(x) for x in grupos.values()])}
    print(json.dumps(S, indent=1))
    (RAIZ / "results/f5_independiente.json").write_text(json.dumps({"resumen": S, "grupos": GRUPOS, "conjuntos": R}, indent=1) + "\n")
