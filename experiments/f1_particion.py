"""Piloto 1D: qué partición usar para elegir (retención 10-50 % o K = 2, 5, 10) con entrenamientos reales.

Datos: inria-soda/tabular-benchmark (procedentes de OpenML), sin los conjuntos reservados para la Fase 4. N filas para elegir y reentrenar.
    DATOS=carpeta python experiments/f1_particion.py     # escribe results/f1_particion.json
"""
import json
import os
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

from e1_conjuntos import abre

RAIZ = Path(__file__).resolve().parent.parent
REV = "main"
CLF = ("Diabetes130US", "MagicTelescope", "MiniBooNE", "bank-marketing", "credit", "default-of-credit-card-clients", "eye_movements", "heloc", "jannis")
REG = ("Bike_Sharing_Demand", "MiamiHousing2016", "cpu_act", "diamonds", "medical_charges", "sulfur", "superconduct", "wine_quality", "nyc-taxi-green-dec-2016")
N, T, REPL, PRUEBA = 500, 32, 6, 4000
RHOS, KS = (0.1, 0.2, 0.33, 0.5), (2, 5, 10)
EPS = float(np.finfo(np.float32).eps)


def configuracion(rng, clf):
    f = rng.choice(["lineal", "vecinos", "arbol", "gbdt"])
    u = lambda a, b: float(np.exp(rng.uniform(np.log(a), np.log(b))))
    if f == "lineal":
        a = u(1e-3, 1e3)
        return lambda: LogisticRegression(C=a, max_iter=300) if clf else Ridge(alpha=a)
    if f == "vecinos":
        k, w = int(u(2, 60)), str(rng.choice(["uniform", "distance"]))
        return lambda: (KNeighborsClassifier if clf else KNeighborsRegressor)(k, weights=w)
    if f == "arbol":
        d, h = int(rng.integers(2, 14)), int(u(1, 40))
        return lambda: (DecisionTreeClassifier if clf else DecisionTreeRegressor)(max_depth=d, min_samples_leaf=h, random_state=0)
    p = dict(learning_rate=u(0.02, 0.4), num_leaves=int(u(4, 48)), min_child_samples=int(u(3, 40)), n_estimators=int(u(15, 120)))
    return lambda: (lgb.LGBMClassifier if clf else lgb.LGBMRegressor)(**p, n_jobs=1, verbose=-1, random_state=0)


def perdidas(m, X, y, clf, var):
    if clf:
        p = m.predict_proba(X)[:, 1]
        return -np.log(np.clip(np.where(y > 0.5, p, 1 - p), EPS, 1))
    return (m.predict(X) - y) ** 2 / var


def tarea(x):
    d, clf = x
    f = Path(os.environ["DATOS"]) / f"{'clf' if clf else 'reg'}_{d}.csv"
    if not f.exists():
        f.write_bytes(abre(f"https://huggingface.co/datasets/inria-soda/tabular-benchmark/resolve/{REV}/{'clf' if clf else 'reg'}_num/{d}.csv").read())
    D = pd.read_csv(f, nrows=60000)
    if clf:
        D[D.columns[-1]] = pd.factorize(D[D.columns[-1]], sort=True)[0]
    D = D.to_numpy(float)
    X, y = D[:, :-1], D[:, -1]
    if clf:
        y = (y == y.max()).astype(float)
    esquemas = [("retencion", r) for r in RHOS] + [("K", k) for k in KS]
    R = {f"{a}_{b}": np.zeros((REPL, T)) for a, b in esquemas}
    G = np.zeros((REPL, T))
    for b in range(REPL):
        rng = np.random.default_rng([b, sum(map(ord, d))])
        o = rng.permutation(len(y))
        e = StandardScaler().fit(X[o[:N]])
        A, B = e.transform(X[o[:N]]), e.transform(X[o[N:N + PRUEBA]])
        yA, yB = y[o[:N]], y[o[N:N + PRUEBA]]
        if len(set(yA)) < 2:
            continue
        var = yB.var()
        if not clf:  # escala común para que ridge y vecinos no dependan de las unidades
            s = yA.std()
            yA, yB, var = (yA - y[o[:N]].mean()) / s, (yB - y[o[:N]].mean()) / s, var / s**2
        for t in range(T):
            c = configuracion(rng, clf)
            G[b, t] = perdidas(c().fit(A, yA), B, yB, clf, var).mean()
            for a, k in esquemas:
                if a == "retencion":
                    v = int(k * N)
                    R[f"{a}_{k}"][b, t] = perdidas(c().fit(A[v:], yA[v:]), A[:v], yA[:v], clf, var).mean()
                else:
                    q = np.arange(N) % k
                    R[f"{a}_{k}"][b, t] = np.mean([perdidas(c().fit(A[q != j], yA[q != j]), A[q == j], yA[q == j], clf, var).mean() for j in range(k)])
    esc = np.median(G, 1) - G.min(1)
    out = {}
    for k, V in R.items():
        g = np.array([[G[b, np.argmin(V[b, :t])] for t in (4, 8, 16, 32)] for b in range(REPL)])
        out[k] = ((g - G.min(1)[:, None]) / esc[:, None]).mean(0).tolist()
    return d, out


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    Path(os.environ["DATOS"]).mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        R = dict(ex.map(tarea, [(d, True) for d in CLF] + [(d, False) for d in REG]))
    S = {}
    ref = np.array([r["K_5"][-1] for r in R.values()])
    for k in next(iter(R.values())):
        x = np.array([r[k][-1] for r in R.values()])
        S[k] = {"arrepentimiento_mediano": float(np.median(x)), "arrepentimiento_medio": float(x.mean()), "menos_K5_mediana": float(np.median(x - ref)), "mejor_que_K5": int(np.sum(x < ref))}
        print(k, {a: round(b, 3) for a, b in S[k].items()})
    (RAIZ / "results/f1_particion.json").write_text(json.dumps({"N": N, "T": T, "repeticiones": REPL, "resumen": S, "conjuntos": R}, indent=1) + "\n")
