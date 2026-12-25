"""Estudio 2: validación pequeña de verdad. 500 filas en total, modelos entrenados con 400. Protocolo: docs/PROTOCOL_STUDY2.md.

Brazo A (retención): cada pliegue da un reparto 400/100. Se elige con las 100 y se mide el modelo entrenado con las 400.
Brazo B (validación cruzada): se elige con las 500 filas fuera de pliegue y se mide la media de los cinco modelos.
    DATOS=carpeta python experiments/f5_pequenos.py ensayo|confirmacion [conjuntos...]     # escribe results/f5_<grupo>.json
"""
import json
import os
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import lightgbm as lgb
import numpy as np
import pandas as pd
from scipy.special import gammaln
from sklearn.ensemble import ExtraTreesClassifier, ExtraTreesRegressor, RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.neural_network import MLPClassifier, MLPRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC, SVR

import f4_confirmatorio as f4
from e1_conjuntos import abre
from f4_robustez import caruana_mejorado

el, tr, RAIZ = f4.el, f4.tr, f4.RAIZ
REV = "8d0ff9103525b7e3579b180230fddb3186258301"
URL = "https://huggingface.co/datasets/inria-soda/tabular-benchmark/resolve/"
ENSAYO = ("clf_num/credit", "clf_num/eye_movements", "reg_num/wine_quality", "reg_num/superconduct")  # ya usados en el piloto 1D
CONFIRMACION = ("clf_num/Bioresponse", "clf_num/california", "clf_num/electricity", "clf_num/house_16H", "clf_num/pol", "clf_cat/albert", "clf_cat/compas-two-years", "clf_cat/road-safety",
                "reg_num/Ailerons", "reg_num/Brazilian_houses", "reg_num/abalone", "reg_num/elevators", "reg_num/house_sales", "reg_num/yprop_4_1", "reg_cat/Airlines_DepDelay_1M",
                "reg_cat/Allstate_Claims_Severity", "reg_cat/Mercedes_Benz_Greener_Manufacturing", "reg_cat/SGEMM_GPU_kernel_performance", "reg_cat/analcatdata_supreme",
                "reg_cat/particulate-matter-ukair-2017", "reg_cat/seattlecrime6", "reg_cat/topo_2_1", "reg_cat/visualizing_soil")
FAMILIAS = ("lineal", "vecinos", "bosque", "gbdt", "red", "svm")
N, PLIEGUES, POR_FAMILIA, REPL, PRUEBA, K = 500, 5, 40, 4, 2000, 20
C = POR_FAMILIA * len(FAMILIAS)
T = np.unique(np.round(np.geomspace(1, C, 30)).astype(int))


def configuracion(f, rng, clf):
    u = lambda a, b: float(np.exp(rng.uniform(np.log(a), np.log(b))))
    if f == "lineal":
        a = u(1e-4, 1e3)
        return lambda: LogisticRegression(C=a, max_iter=300) if clf else Ridge(alpha=1 / a)
    if f == "vecinos":
        k, w, p = int(u(2, 80)), str(rng.choice(["uniform", "distance"])), int(rng.integers(1, 3))
        return lambda: (KNeighborsClassifier if clf else KNeighborsRegressor)(k, weights=w, p=p)
    if f == "bosque":
        q = dict(n_estimators=int(u(20, 80)), min_samples_leaf=int(u(1, 20)), max_features=u(0.1, 1.0), random_state=0)
        M = ((ExtraTreesClassifier if clf else ExtraTreesRegressor), (RandomForestClassifier if clf else RandomForestRegressor))[int(rng.integers(2))]
        return lambda: M(**q)
    if f == "gbdt":
        q = dict(learning_rate=u(0.02, 0.4), num_leaves=int(u(3, 32)), min_child_samples=int(u(3, 40)), n_estimators=int(u(15, 120)), colsample_bytree=u(0.3, 1.0))
        return lambda: (lgb.LGBMClassifier if clf else lgb.LGBMRegressor)(**q, n_jobs=1, verbose=-1, random_state=0)
    if f == "red":
        h = int(u(8, 96))
        q = dict(hidden_layer_sizes=(h,) * int(rng.integers(1, 3)), alpha=u(1e-5, 3), learning_rate_init=u(5e-4, 2e-2), max_iter=int(u(15, 100)), random_state=0)
        return lambda: (MLPClassifier if clf else MLPRegressor)(**q)
    c, g = u(1e-2, 1e3), u(1e-4, 1)
    return lambda: SVC(C=c, gamma=g, probability=True, random_state=0) if clf else SVR(C=c, gamma=g)


def lee(ruta):
    clf = ruta.startswith("clf")
    f = Path(os.environ["DATOS"]) / f"{ruta.split('_')[0]}_{ruta.split('/')[1]}.csv"
    if not f.exists():
        t = f.with_suffix(".tmp")
        t.write_bytes(abre(f"{URL}{REV}/{ruta}.csv").read())
        t.rename(f)
    D = pd.read_csv(f, nrows=200000)
    for c in D.columns:
        if clf and c == D.columns[-1] or not pd.api.types.is_numeric_dtype(D[c]):
            D[c] = pd.factorize(D[c], sort=True)[0]  # categorías de texto: código entero en orden alfabético
    D = D.to_numpy(float)
    y = D[:, -1]
    return D[:, :-1], (y == y.max()).astype(float) if clf else y, clf


def probabilidad_de_ganar(n):
    """P(la k-ésima mejor es la ganadora | se prueban t de n sin repetir), exacta. Matriz (len(T), n)."""
    lc = lambda a, b: gammaln(a + 1) - gammaln(b + 1) - gammaln(a - b + 1)
    k = np.arange(n)
    return np.array([np.where(n - 1 - k >= t - 1, np.exp(lc(np.maximum(n - 1 - k, t - 1), t - 1) - lc(n, t)), 0.0) for t in T])


def evalua(QV, QT, tipo, rng):
    """Elige con QV (configuraciones, filas de validación) y mide en QT. Devuelve los riesgos de cada regla."""
    v, r = el.perdida(QV, tipo).mean(1), el.perdida(QT, tipo).mean(1)
    o = np.argsort(v, kind="stable")
    mezcla = lambda i: float(el.perdida(QT[i].mean(0), tipo).mean())
    z = {f"k{k}": mezcla(o[:k]) for k in (5, 10, 20, 50)}
    return z | {"una": (probabilidad_de_ganar(len(v)) @ r[o]).tolist(), "todas": mezcla(o), "caruana": mezcla(el.caruana(QV, tipo, 50)),
                "caruana_mejorado": mezcla(o[:100][caruana_mejorado(QV[o[:100]], tipo, rng)])}


def tarea(x):
    ruta, b = x
    warnings.filterwarnings("ignore")
    X, y, clf = lee(ruta)
    tipo = "binario" if clf else "regresion"
    rc, rng = np.random.default_rng(tr.semilla(ruta, "f5-configuraciones")), np.random.default_rng(tr.semilla(ruta, f"f5-muestra-{b}"))
    conf = [configuracion(f, rc, clf) for f in FAMILIAS for _ in range(POR_FAMILIA)]
    o = rng.permutation(len(y))
    A, B = o[:N], o[N:N + PRUEBA]
    sd = y[B].std()  # la pérdida se divide por la varianza del test
    OOF, TEST = np.empty((C, N)), np.empty((PLIEGUES, C, len(B)))
    q = np.arange(N) % PLIEGUES
    for j in range(PLIEGUES):
        E, V = A[q != j], A[q == j]
        e = StandardScaler().fit(X[E])
        XE, XV, XB = e.transform(X[E]), e.transform(X[V]), e.transform(X[B])
        m, s = (0.0, 1.0) if clf else (y[E].mean(), max(y[E].std(), 1e-12))
        for i, c in enumerate(conf):
            M = c().fit(XE, (y[E] - m) / s)
            for Z, yy, a in ((XV, y[V], "v"), (XB, y[B], "t")):
                p = M.predict_proba(Z)[:, 1] if clf else m + s * M.predict(Z)
                Q = np.where(yy > 0.5, p, 1 - p) if clf else (p - yy) / sd
                if a == "v":
                    OOF[i, q == j] = Q
                else:
                    TEST[j, i] = Q
    assert np.isfinite(OOF).all() and np.isfinite(TEST).all()
    a = [evalua(OOF[:, q == j], TEST[j], tipo, rng) for j in range(PLIEGUES)]
    riesgo = np.mean([el.perdida(TEST[j], tipo).mean(1) for j in range(PLIEGUES)], 0)
    return ruta, b, {"A": {k: np.mean([z[k] for z in a], 0).tolist() for k in a[0]}, "B": evalua(OOF, TEST.mean(0), tipo, rng), "riesgo": riesgo.tolist(), "filas": len(y), "prueba": len(B)}


def resume(R):
    """R: {ruta: [resultado por repetición]}. Diferencias en márgenes; negativo = gana la media de 20."""
    D = {}
    for d, x in R.items():
        r = np.mean([z["riesgo"] for z in x], 0)
        marg = float(np.median(r) - np.quantile(r, 0.01))
        D[d] = {"filas": x[0]["filas"], "margen": marg} | {h: {k: np.mean([z[h][k] for z in x], 0).tolist() for k in x[0][h]} for h in "AB"}
    S = {}
    for h in "AB":
        g = lambda k: np.array([np.array(c[h][k]) / c["margen"] for c in D.values()])
        una, k20 = g("una"), g("k20")
        ot = una[:, -1] - una.min(1)
        S[h] = {"k20_menos": {"parada_fija": f4.signo(k20 - una.min(1)), "una": f4.signo(k20 - una[:, -1])} | {k: f4.signo(k20 - g(k)) for k in ("k5", "k10", "k50", "todas", "caruana", "caruana_mejorado")},
                "mejorado_menos_una": f4.signo(g("caruana_mejorado") - una[:, -1]), "ot": {"mediana": float(np.median(ot)), "prevalencia": int(np.sum(ot >= 0.1))},
                "pct_frente_a_una": float(np.median([100 * (c[h]["k20"] / c[h]["una"][-1] - 1) for c in D.values()])), "pct_frente_a_fija": float(np.median([100 * (c[h]["k20"] / min(c[h]["una"]) - 1) for c in D.values()]))}
    S["A_k20_menos_B_una"] = f4.signo([(c["A"]["k20"] - c["B"]["una"][-1]) / c["margen"] for c in D.values()])
    P = {"S1": S["A"]["k20_menos"]["parada_fija"], "S2": S["B"]["k20_menos"]["una"]}
    ph = f4.holm({k: v["p_signo"] for k, v in P.items()})
    H = {k: {"p": v["p_signo"], "p_holm": ph[k], "efecto_mediano": v["mediana"], "gana": v["gana"], "n": v["n"], "se_confirma": bool(ph[k] < 0.05 and v["mediana"] <= f4.RELEVANTE)} for k, v in P.items()}
    return {"n": len(D), "hipotesis": H, "resumen": S, "conjuntos": D}


if __name__ == "__main__":
    grupo = sys.argv[1]
    rutas = {"ensayo": ENSAYO, "confirmacion": CONFIRMACION}[grupo]
    repl = 1 if grupo == "ensayo" else REPL
    Path(os.environ["DATOS"]).mkdir(parents=True, exist_ok=True)
    cache = Path(os.environ["DATOS"]) / f"f5_{grupo}"
    cache.mkdir(exist_ok=True)
    for r in rutas:  # descarga antes de repartir el trabajo
        lee(r)
    hechas = lambda r, b: cache / f"{r.replace('/', '_')}_{b}.json"
    falta = [(r, b) for b in range(repl) for r in rutas if not hechas(r, b).exists()]
    with ProcessPoolExecutor(4) as ex:
        for r, b, z in ex.map(tarea, falta):
            hechas(r, b).write_text(json.dumps(z))
            print(r, b, flush=True)
    out = resume({r: [json.loads(hechas(r, b).read_text()) for b in range(repl)] for r in rutas})
    print(json.dumps(out["hipotesis"], indent=1))
    (RAIZ / f"results/f5_{grupo}.json").write_text(json.dumps({"N": N, "configuraciones": C, "repeticiones": repl, "T": T.tolist()} | out, indent=1) + "\n")
