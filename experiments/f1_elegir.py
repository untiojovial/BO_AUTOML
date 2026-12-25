"""Pilotos 1C y 1E: Caruana según M, stacking, calibración, y reglas que solo ven la muestra de validación (GUARD y alternativas).

    TABREPO=carpeta python experiments/f1_elegir.py       # escribe results/f1_elegir.json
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

MS, T, REPL, RIESGO = (100, 400), 1000, 16, 2500
PASOS = np.array([1, 2, 3, 5, 8, 12, 20, 35, 50, 100])
MARCAS = np.unique(np.round(np.geomspace(1, T, 30)).astype(int))


def ece(q, y, cajas=10):
    p = np.where(y > 0.5, q, 1 - q)
    c = np.minimum((p * cajas).astype(int), cajas - 1)
    return float(sum(abs(p[c == k].mean() - y[c == k].mean()) * np.mean(c == k) for k in range(cajas) if np.any(c == k)))


def conjunto(d):
    P, y, fam, _, tipo = tr.carga(Path(os.environ["TABREPO"]), d)
    Q = el.representa(P, y, tipo).astype(np.float64)
    del P
    X = el.perdida(Q, tipo)
    w = cv.pesos_por_familia(fam)
    n = X.shape[1]
    out = {"tipo": tipo, "margen": cv.margen(X.mean(1), w)}
    for m in MS:
        if n < 2 * m:
            continue
        rng = np.random.default_rng(tr.semilla(d, f"f1-elegir-{m}"))
        res, cal = {}, {}
        anota = lambda k, x: res.setdefault(k, []).append(float(x))
        for b in range(REPL):
            o = rng.permutation(n)
            S, B = o[:m], o[m:][:RIESGO]
            s = rng.choice(len(w), T, p=w)  # con reemplazo, como en E1
            s = s[np.sort(np.unique(s, return_index=True)[1])]
            XS, QS, QB, r = X[np.ix_(s, S)], Q[np.ix_(s, S)], Q[np.ix_(s, B)], X[np.ix_(s, B)].mean(1)
            marcas = np.unique(np.minimum(MARCAS, len(s)))
            g = el.reglas(XS, fam[s], rng, marcas)
            for k, j in g.items():
                anota(k, r[j])
            anota("mejor_posible", r.min())
            lid = np.array([np.argmin(XS[:t].mean(1)) for t in marcas])
            for t, j in zip(marcas, lid):
                anota(f"T{t}" if t < len(s) else "T_final", r[j])
            c = el.caruana(QS, tipo, PASOS[-1])
            mez = {f"caruana_{M}": np.bincount(c[:M], minlength=len(s)) / M for M in PASOS}
            mez["stacking"] = el.stacking(QS, tipo)
            mez["media_10_mejores"] = np.isin(np.arange(len(s)), np.argsort(XS.mean(1))[:10]) / 10
            mez["media_de_todas"] = np.full(len(s), 1 / len(s))
            for k, a in mez.items():
                qb = a @ QB
                anota(k, el.perdida(qb, tipo).mean())
                if tipo == "binario" and k in ("caruana_1", "caruana_50", "stacking"):
                    cal.setdefault(k, []).append(ece(qb, y[B]))
        out[str(m)] = {"riesgo": {k: float(np.mean(v)) for k, v in res.items() if len(v) == REPL},
                       "ece": {k: float(np.mean(v)) for k, v in cal.items()}}
    return d, out


def compara(R, m, k, ref="sin_parada"):
    """Diferencia de riesgo con la referencia, en unidades del margen de cada conjunto."""
    x = np.array([(r[m]["riesgo"][k] - r[m]["riesgo"][ref]) / r["margen"] for r in R.values() if m in r])
    b = np.random.default_rng(0).integers(0, len(x), (4000, len(x)))
    return {"mediana": float(np.median(x)), "media": float(x.mean()), "ic95_mediana": np.quantile(np.median(x[b], 1), [0.025, 0.975]).tolist(),
            "mejora": int(np.sum(x < 0)), "n": len(x)}


if __name__ == "__main__":
    from e1_sensibilidad import TRUNCADOS

    ds = [d for d in json.loads((RAIZ / "results/e1_conjuntos.json").read_text())["desarrollo"] if d not in TRUNCADOS]
    with ProcessPoolExecutor(4) as ex:
        R = dict(ex.map(conjunto, ds))
    S = {}
    for m in map(str, MS):
        ks = [k for k in next(r for r in R.values() if m in r)[m]["riesgo"] if not k.startswith("T")]
        S[m] = {k: compara(R, m, k) for k in ks}
        fijos = [k for k in next(r for r in R.values() if m in r)[m]["riesgo"] if k.startswith("T") and all(k in r[m]["riesgo"] for r in R.values() if m in r)]
        S[m]["mejor_T_fijo"] = min((dict(compara(R, m, k), T=k) for k in fijos), key=lambda x: x["mediana"])
        x = np.array([[r[m]["riesgo"][f"caruana_{M}"] for M in PASOS] for r in R.values() if m in r])
        S[m]["caruana_M_mejor"] = PASOS[x.argmin(1)].tolist()
        S[m]["ece"] = {k: float(np.median([r[m]["ece"][k] for r in R.values() if m in r and r[m]["ece"]])) for k in ("caruana_1", "caruana_50", "stacking")}
        print("m =", m)
        for k, v in S[m].items():
            print("  ", k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items() if a != "ic95_mediana"} if isinstance(v, dict) else v)
    (RAIZ / "results/f1_elegir.json").write_text(json.dumps({"resumen": S, "conjuntos": R}, indent=1) + "\n")
