"""Piloto EXPLORATORIO: promediar las k mejores en lugar de quedarse con la primera. ¿Desaparece el overtuning? ¿Cuántas conviene promediar?

    TABREPO=carpeta python experiments/f1_promedio.py       # escribe results/f1_promedio.json
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))
from automloverfit import curvas as cv
from automloverfit import elegir as el
from automloverfit import tabrepo as tr

MS, REPL, RIESGO = (50, 100, 200, 400), 60, 1500
KS = np.array([1, 2, 3, 5, 10, 20, 50, 100])
TS = np.array([1, 3, 10, 30, 100, 300, 1000])


def conjunto(d):
    P, y, fam, _, tipo = tr.carga(Path(os.environ["TABREPO"]), d)
    Q = el.representa(P, y, tipo)
    del P
    X, w = el.perdida(Q, tipo), cv.pesos_por_familia(fam)
    n = X.shape[1]
    out = {"tipo": tipo, "margen": cv.margen(X.mean(1), w)}
    for m in MS:
        if n < 2 * m:
            continue
        rng = np.random.default_rng(tr.semilla(d, f"f1-promedio-{m}"))
        R = np.full((REPL, len(TS), len(KS)), np.nan)
        for b in range(REPL):
            o = rng.permutation(n)
            S, B = o[:m], o[m:][:RIESGO]
            v = X[:, S].mean(1)
            QB = Q[:, B]
            s = rng.choice(len(w), TS[-1], p=w)
            for i, t in enumerate(TS):
                u = np.unique(s[:t])
                u = u[np.argsort(v[u], kind="stable")][: KS[-1]]
                a = np.cumsum(QB[u], 0)
                for j, k in enumerate(KS):
                    if k <= t:
                        q = min(k, len(u))
                        R[b, i, j] = el.perdida(a[q - 1] / q, tipo).mean()
        out[str(m)] = R.mean(0).tolist()
    return d, out


if __name__ == "__main__":
    from e1_sensibilidad import TRUNCADOS

    ds = [d for d in json.loads((RAIZ / "results/e1_conjuntos.json").read_text())["desarrollo"] if d not in TRUNCADOS]
    with ProcessPoolExecutor(4) as ex:
        R = dict(ex.map(conjunto, ds))
    S = {}
    for m in map(str, MS):
        A = np.array([(np.array(r[m]) - np.nanmin(np.array(r[m])[:, 0])) / r["margen"] for r in R.values() if m in r])  # 0 = una sola con el mejor T a posteriori
        fin = A[:, -1]
        ot = fin - np.nanmin(A, 1)
        S[m] = {"n": len(A), "frente_a_mejor_T": dict(zip(map(str, KS.tolist()), np.median(fin, 0).tolist())), "gana_a_mejor_T": dict(zip(map(str, KS.tolist()), np.mean(fin < 0, 0).tolist())),
                "ot_mediana": dict(zip(map(str, KS.tolist()), np.median(ot, 0).tolist())), "ot_prevalencia": dict(zip(map(str, KS.tolist()), np.mean(ot >= 0.1, 0).tolist())),
                "k_mejor": np.bincount(fin.argmin(1), minlength=len(KS)).tolist()}
        print("m", m, "n", len(A))
        for a, b in S[m].items():
            if a != "n":
                print("   ", a, {k: round(v, 2) for k, v in b.items()} if isinstance(b, dict) else dict(zip(KS.tolist(), b)))
    (RAIZ / "results/f1_promedio.json").write_text(json.dumps({"K": KS.tolist(), "T": TS.tolist(), "resumen": S, "conjuntos": R}, indent=1) + "\n")
