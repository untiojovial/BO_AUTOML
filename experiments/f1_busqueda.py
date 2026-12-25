"""Piloto 1B: ¿existe el T* interior con búsqueda bayesiana de verdad? GP-EI y TPE sobre la reserva de TabRepo, frente a azar.

Cada conjunto se parte en validación (m filas) y riesgo (el resto). La búsqueda solo ve la pérdida media en las m filas.
    TABREPO=carpeta python experiments/f1_busqueda.py [desarrollo|confirmacion]     # escribe results/f1_busqueda.json
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy.stats import norm

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))
from automloverfit import curvas as cv
from automloverfit import tabrepo as tr

M, T, INI, REPL = 100, 200, 15, 24
MARCAS = np.unique(np.round(np.geomspace(1, T, 24)).astype(int))


def atributos(nombres, fam, H):
    """Una columna por familia y otra por hiperparámetro (tipificado; 0 si no es de esa familia)."""
    filas, claves = [], {}
    for n, f in zip(nombres, fam):
        r = {("fam", f): 1.0}
        for k, v in H[n].items():
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                r[f, k] = float(np.log(v)) if v > 0 and k not in ("dropout_prob", "colsample_bytree", "feature_fraction") else float(v)
            else:
                r[f, k, str(v)] = 1.0
        filas.append(r)
        for k in r:
            claves.setdefault(k, len(claves))
    X = np.zeros((len(filas), len(claves)))
    for i, r in enumerate(filas):
        for k, v in r.items():
            X[i, claves[k]] = v
    for k, j in claves.items():
        q = fam == k[0]
        if k[0] != "fam":
            s = X[q, j].std()
            X[q, j] = (X[q, j] - X[q, j].mean()) / s if s > 0 else 0
    return X


def ini(v, w, rng):
    return list(rng.choice(len(v), INI, replace=False, p=w))


def objetivo(y):
    """Logaritmo y recorte por arriba: lo habitual para que unas pocas configuraciones malísimas no dominen el modelo."""
    z = np.log(np.maximum(y, 1e-9))
    return np.minimum(z, np.median(z) + 2 * (np.median(z) - z.min()) + 1e-9)


def gp_ei(v, D2, w, rng, brecha=None):
    """`brecha`, si se da, es un diccionario donde se anota t -> cota del arrepentimiento restante (Makarova et al., 2022)."""
    s = ini(v, w, rng)
    K, ruido, cada = None, None, 25
    while len(s) < T:
        t = len(s)
        y = objetivo(v[s])
        mu, sd = y.mean(), y.std() + 1e-12
        z = (y - mu) / sd
        if K is None or t % cada == 0:  # escala y ruido por verosimilitud marginal en una rejilla
            mejor = None
            for l2 in (2.0, 6.0, 18.0):
                k = np.exp(-D2[np.ix_(s, s)] / (2 * l2))
                a, U = np.linalg.eigh(k)
                q = (U.T @ z) ** 2
                for r in (1e-3, 1e-2, 1e-1, 0.5):
                    d = np.maximum(a, 0) + r
                    lv = -0.5 * (t * np.log(np.mean(q / d)) + np.log(d).sum())
                    if mejor is None or lv > mejor[0]:
                        mejor = lv, l2, r
            _, l2, ruido = mejor
            K = np.exp(-D2 / (2 * l2)).astype(np.float64)
            C = np.linalg.cholesky(K[np.ix_(s, s)] + ruido * np.eye(t))
            V = np.linalg.solve(C, K[s])
        b = np.linalg.solve(C, z) if len(C) == t else None
        m = b @ V
        va = np.maximum(1 - np.einsum("ij,ij->j", V, V), 1e-10)
        dt = np.sqrt(va)
        if brecha is not None:
            c = np.sqrt(2 * np.log(len(v) * t**2 * np.pi**2 / 0.6) / 5) * dt
            brecha[t] = sd * float((m + c)[s].min() - (m - c).min())
        u = (z.min() - m) / dt
        ei = dt * (u * norm.cdf(u) + norm.pdf(u))
        ei[s] = -1
        n = int(np.argmax(ei))
        c = V[:, n]
        d = np.sqrt(max(1 + ruido - c @ c, 1e-10))
        V = np.vstack([V, (K[n] - c @ V) / d])
        C = np.block([[C, np.zeros((t, 1))], [c[None], np.array([[d]])]])
        s.append(n)
    return s


def tpe(v, D2, w, rng, gamma=0.2, cand=64, h2=2.0):
    s = ini(v, w, rng)
    G = np.exp(-D2 / (2 * h2))
    lw = w / w.max()
    while len(s) < T:
        o = np.argsort(v[s])
        k = max(2, int(np.ceil(gamma * len(s))))
        a = np.asarray(s)
        l = (G[a[o[:k]]].sum(0) + lw) / (k + 1)
        g = (G[a[o[k:]]].sum(0) + lw) / (len(s) - k + 1)
        p = l.copy()
        p[a] = 0
        c = rng.choice(len(v), cand, p=p / p.sum())
        s.append(int(c[np.argmax(l[c] / g[c])]))
    return s


def azar(v, D2, w, rng):
    return list(rng.choice(len(v), T, replace=False, p=w))


METODOS = {"azar": azar, "tpe": tpe, "gp_ei": gp_ei}


def conjunto(d):
    D = Path(os.environ["TABREPO"])
    H = json.loads((D / "hiperparametros.json").read_text())
    P, y, fam, nom, tipo = tr.carga(D, d)
    q = np.array([n in H for n in nom])
    X = tr.perdidas(P[q], y, tipo)
    fam, nom = fam[q], nom[q]
    A = atributos(nom, fam, H)
    n2 = (A**2).sum(1)
    D2 = np.maximum(n2[:, None] + n2 - 2 * A @ A.T, 0)
    w = cv.pesos_por_familia(fam)
    w = w / w.sum()
    rng = np.random.default_rng(tr.semilla(d, "f1-busqueda"))
    n, tot = X.shape[1], X.sum(1)
    R = {k: np.empty((REPL, len(MARCAS))) for k in METODOS}
    O = {k: np.empty((REPL, len(MARCAS))) for k in METODOS}
    for b in range(REPL):
        v = X[:, rng.choice(n, M, replace=False)].mean(1)
        r = (tot - M * v) / (n - M)
        for k, f in METODOS.items():
            s = np.asarray(f(v, D2, w, rng))
            g = np.array([s[np.argmin(v[s[:t]])] for t in MARCAS])
            R[k][b], O[k][b] = r[g], r[g] - v[g]
    L = X.mean(1)
    return d, {"margen": cv.margen(L, w), "configuraciones": len(L),
               **{k: {"riesgo": R[k].mean(0).tolist(), "ee": (R[k].std(0) / np.sqrt(REPL)).tolist(), "optimismo": O[k].mean(0).tolist()} for k in METODOS}}


if __name__ == "__main__":
    from e1_sensibilidad import TRUNCADOS

    grupo = sys.argv[1] if len(sys.argv) > 1 else "desarrollo"
    ds = [d for d in json.loads((RAIZ / "results/e1_conjuntos.json").read_text())[grupo] if d not in TRUNCADOS]
    with ProcessPoolExecutor(4) as ex:
        R = dict(ex.map(conjunto, ds))
    S = {}
    for k in METODOS:
        c = np.array([np.array(r[k]["riesgo"]) / r["margen"] for r in R.values()])
        o = np.array([np.array(r[k]["optimismo"]) / r["margen"] for r in R.values()])
        ot = c[:, -1] - c.min(1)
        S[k] = {"ot_mediana": float(np.median(ot)), "prevalencia": float(np.mean(ot >= 0.1)), "T_mejor_mediano": float(np.median(MARCAS[c.argmin(1)])),
                "riesgo_medio_menos_azar_T200": None, "optimismo_mediano_T200": float(np.median(o[:, -1]))}
    base = np.array([np.array(r["azar"]["riesgo"])[-1] / r["margen"] for r in R.values()])
    for k in METODOS:
        x = np.array([np.array(r[k]["riesgo"])[-1] / r["margen"] for r in R.values()]) - base
        S[k]["riesgo_medio_menos_azar_T200"] = float(np.median(x))
        print(k, {a: round(b, 3) for a, b in S[k].items()})
    (RAIZ / f"results/f1_busqueda{'' if grupo == 'desarrollo' else '_' + grupo}.json").write_text(
        json.dumps({"resumen": S, "marcas": MARCAS.tolist(), "conjuntos": R}, indent=1) + "\n")
