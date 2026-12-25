"""Fase 1, EXPLORATORIO: qué parte del ruido de validación causa el overtuning.

Diseño 2x2 sobre los conjuntos de desarrollo: ruido con su forma real o gaussiano con las mismas covarianzas, y filas de validación
compartidas por todas las configuraciones o independientes. Se calcula con la mitad A y se compara con lo observado en B (E1).
    TABREPO=carpeta python experiments/f1_mecanismo.py      # escribe results/f1_mecanismo.json
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy.stats import spearmanr

import e1_fuego as e1
from automloverfit import curvas as cv
from automloverfit import tabrepo as tr
from e1_sensibilidad import TRUNCADOS

M, REPL, CELDAS = 100, 80, ("real_compartido", "gauss_compartido", "real_indep", "gauss_indep")


def celdas(X, w, m, rng, repl=REPL):
    """Todas usan el mismo estimador: puntuación en m filas y riesgo en las restantes, sin la parte común a todas."""
    X = X - w @ X
    n, tot, mu = X.shape[1], X.sum(1), X.mean(1)
    E = X - mu[:, None]
    f = np.sqrt((1 - m / n) / m)
    s = E.std(1)
    val = {k: np.empty((len(X), repl)) for k in CELDAS}
    for b in range(repl):
        val["real_compartido"][:, b] = X[:, rng.choice(n, m, replace=False)].mean(1)
        val["gauss_compartido"][:, b] = mu + f * (E @ rng.standard_normal(n)) / np.sqrt(n)
        val["gauss_indep"][:, b] = mu + f * s * rng.standard_normal(len(X))
        i = np.argpartition(rng.random((len(X), n), dtype=np.float32), m, axis=1)[:, :m]
        val["real_indep"][:, b] = np.take_along_axis(X, i, 1).mean(1)
    return {k: cv.curva(v, (tot[:, None] - m * v) / (n - m), w).mean(1) for k, v in val.items()}


def conjunto(d):
    P, y, fam, _, tipo = tr.carga(Path(os.environ["TABREPO"]), d)
    out = {}
    for cual in ("principal", "error"):
        if cual == "error" and tipo == "regresion":
            continue
        X = tr.perdidas(P, y, tipo, cual)
        rng = np.random.default_rng(tr.semilla(d, "e1-" + cual))
        A = X[:, rng.permutation(X.shape[1])[: X.shape[1] // 2]][:, :2000]  # la misma mitad A que E1
        w, L = cv.pesos_por_familia(fam), cv.bloques(A, fam)[0]
        out[cual] = {k: cv.resumen(c, L, w) for k, c in celdas(A, w, M, rng).items()}
        E = A - w @ A
        E = E - E.mean(1, keepdims=True)
        out[cual]["asimetria"] = float(w @ (np.mean(E**3, 1) / np.maximum(E.std(1), 1e-12) ** 3))
    return d, out


if __name__ == "__main__":
    ds = [d for d in json.loads((e1.RAIZ / "results/e1_conjuntos.json").read_text())["desarrollo"] if d not in TRUNCADOS]
    obs = json.loads((e1.RAIZ / "results/e1_fuego.json").read_text())["conjuntos"]
    with ProcessPoolExecutor(4) as ex:
        R = dict(ex.map(conjunto, ds))
    S = {}
    for cual in ("principal", "error"):
        q = [d for d in ds if cual in R[d]]
        o = np.array([obs[d][cual]["100"]["observado"]["ot"] for d in q])
        S[cual] = {"observado": {"mediana": float(np.median(o)), "prevalencia": float(np.mean(o >= 0.1))}}
        for k in CELDAS:
            x = np.array([R[d][cual][k]["ot"] for d in q])
            S[cual][k] = {"spearman": float(spearmanr(x, o)[0]), "mediana": float(np.median(x)), "prevalencia": float(np.mean(x >= 0.1)),
                          "error_abs_mediano": float(np.median(np.abs(x - o)))}
            print(f"{cual:9s} {k:17s}", {a: round(b, 2) for a, b in S[cual][k].items()})
        print(cual, "observado", {a: round(b, 2) for a, b in S[cual]["observado"].items()}, "asimetría mediana", round(float(np.median([R[d][cual]["asimetria"] for d in q])), 1))
    (e1.RAIZ / "results/f1_mecanismo.json").write_text(json.dumps({"resumen": S, "conjuntos": R}, indent=1) + "\n")
