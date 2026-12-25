"""Piloto EXPLORATORIO: ¿la ventaja de promediar depende de medir el riesgo fuera de pliegue (un modelo por fila) o en test (bolsa de 8)?

Mismas selecciones, medidas en los dos sitios.    TABREPO=carpeta python experiments/f1_test_exterior.py   # results/f1_test_exterior.json
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

import f4_confirmatorio as f4
from automloverfit import curvas as cv
from automloverfit import elegir as el
from automloverfit import tabrepo as tr
from e1_sensibilidad import TRUNCADOS

MS, REPL, MARCAS = (100, 400, 1600), 30, np.array([1, 3, 6, 10, 20, 40, 100, 300, 1000])


def conjunto(d):
    D = Path(os.environ["TABREPO"])
    P, y, fam, _, tipo = tr.carga(D, d)
    z = f4.truncado(P)
    Q = el.representa(P, y, tipo)
    P, yt, *_ = tr.carga(D, d, "test")
    z = max(z, f4.truncado(P))
    QT = (P - yt) / y.std() if tipo == "regresion" else el.representa(P, yt, tipo)
    del P
    X, XT, w = el.perdida(Q, tipo), el.perdida(QT, tipo), cv.pesos_por_familia(fam)
    n, nt = X.shape[1], XT.shape[1]
    out = {"excluido": z, "margen": cv.margen(X.mean(1), w), "margen_test": cv.margen(XT.mean(1), w), "filas_test": nt}
    for m in MS:
        if n < m + 500:
            continue
        rng = np.random.default_rng(tr.semilla(d, f"f1-test-{m}"))
        R = []
        for _ in range(REPL):
            o = rng.permutation(n)
            S, B = o[:m], o[m:][:1500]
            s = rng.choice(len(w), 1000, p=w)
            s = s[np.sort(np.unique(s, return_index=True)[1])]
            v = X[np.ix_(s, S)].mean(1)
            r = []
            for Z, XZ, F in ((Q, X, B), (QT, XT, np.arange(nt))):
                una = [XZ[s[np.argmin(v[:t])], F].mean() for t in np.minimum(MARCAS, len(s))]
                a = np.argsort(v, kind="stable")
                r += una + [el.perdida(Z[np.ix_(s[a[:k]], F)].mean(0), tipo).mean() for k in (5, 20, 50)]
            R.append(r)
        out[str(m)] = np.mean(R, 0).tolist()
    return d, out


if __name__ == "__main__":
    ds = [d for d in json.loads((f4.RAIZ / "results/e1_conjuntos.json").read_text())["desarrollo"] if d not in TRUNCADOS]
    with ProcessPoolExecutor(4) as ex:
        R = dict(ex.map(conjunto, ds))
    print("excluidos", {d: r["excluido"] for d, r in R.items() if r["excluido"] > 0.02})
    R = {d: r for d, r in R.items() if r["excluido"] <= 0.02}
    q, S = len(MARCAS) + 3, {}
    for m in map(str, MS):
        S[m] = {}
        for nombre, i, mg in (("fuera_de_pliegue", 0, "margen"), ("test", q, "margen")):
            A = np.array([np.array(r[m][i:i + q]) / r[mg] for r in R.values() if m in r])
            una, ideal, k20 = A[:, len(MARCAS) - 1], A[:, :len(MARCAS)].min(1), A[:, -2]
            S[m][nombre] = {"n": len(A), "ot_una": float(np.median(una - ideal)), "k20_menos_una": f4.signo(k20 - una), "k20_menos_ideal": f4.signo(k20 - ideal)}
            print(m, nombre, len(A), "OT una %.3f" % S[m][nombre]["ot_una"], *(f"{k}: mediana {S[m][nombre][k]['mediana']:+.3f} media {S[m][nombre][k]['media']:+.3f} gana {S[m][nombre][k]['gana']}" for k in ("k20_menos_una", "k20_menos_ideal")))
    print("margen test / margen fuera de pliegue, mediana:", round(float(np.median([r["margen_test"] / r["margen"] for r in R.values()])), 2))
    (f4.RAIZ / "results/f1_test_exterior.json").write_text(json.dumps({"resumen": S, "conjuntos": R}, indent=1) + "\n")
