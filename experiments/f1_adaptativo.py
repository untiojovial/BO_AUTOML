"""Piloto 1A: optimismo del elegido con búsqueda adaptativa (GP-EI) frente a azar, según la caída espectral del ruido de validación.

Candidatos en un círculo de N puntos. Riesgo y ruido son procesos gaussianos independientes con espectro k^-alfa.
    python experiments/f1_adaptativo.py      # escribe results/f1_adaptativo.json
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy.stats import norm

N, T, REPL = 512, 64, 400
ALFAS, SENAL = (0.0, 1.0, 1.5, 2.0, 3.0), (0.0, 1.0)
MARCAS = np.array([1, 4, 8, 16, 32, 64])


def nucleo(alfa):
    k = np.arange(1, N // 2)
    lam = k ** -float(alfa)
    lam /= lam.sum()
    return np.cos(2 * np.pi * np.outer(np.arange(N), k) / N) @ lam  # covarianza según la distancia en el círculo


def muestra(c, rng):
    a = np.maximum(np.fft.fft(c).real, 0)
    z = rng.standard_normal(N) + 1j * rng.standard_normal(N)
    return np.fft.fft(np.sqrt(a / N) * z).real


def ei(y, K, rng, eps=1e-6):
    """GP-EI con el núcleo verdadero de lo observado: el caso más favorable a la búsqueda."""
    s = [int(rng.integers(N))]
    V, C = np.empty((0, N)), None
    b = np.empty(0)
    m, v = np.zeros(N), np.diag(K).copy()
    while True:
        i = s[-1]
        d = np.sqrt(max(v[i], 0) + eps)
        f = (K[i] - (V[:, i] @ V if len(V) else 0)) / d
        z = (y[i] - m[i]) / d
        V = np.vstack([V, f])
        m, v = m + f * z, np.maximum(v - f * f, 1e-12)
        if len(s) == T:
            return np.array(s)
        q = np.sqrt(v)
        u = (y[s].min() - m) / q
        e = q * (u * norm.cdf(u) + norm.pdf(u))
        e[s] = -1
        s.append(int(np.argmax(e)))


def celda(x):
    alfa, senal = x
    rng = np.random.default_rng(int(1000 * alfa) + int(10 * senal))
    ce, cr = nucleo(alfa), nucleo(3.0)
    c = ce + senal**2 * cr
    K = c[(np.arange(N)[:, None] - np.arange(N)) % N]
    O = np.empty((2, REPL, len(MARCAS)))
    for b in range(REPL):
        e, r = muestra(ce, rng), senal * muestra(cr, rng)
        for j, s in enumerate((rng.permutation(N)[:T], ei(r + e, K, rng))):
            g = np.array([s[np.argmin((r + e)[s[:t]])] for t in MARCAS])
            O[j, b] = -e[g]
    m, ee = O.mean(1), O.std(1) / np.sqrt(REPL)
    return {"alfa": alfa, "senal": senal, "azar": m[0].tolist(), "gp_ei": m[1].tolist(), "ee_azar": ee[0].tolist(), "ee_gp_ei": ee[1].tolist(),
            "cociente_T16": float(m[1, 3] / m[0, 3]), "cociente_T64": float(m[1, 5] / m[0, 5]), "todas": float(np.sqrt(2 * np.log(N)))}


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex:
        R = list(ex.map(celda, [(a, s) for s in SENAL for a in ALFAS]))
    for r in R:
        print(r["alfa"], r["senal"], "azar", np.round(r["azar"], 2), "ei", np.round(r["gp_ei"], 2), "cociente T16", round(r["cociente_T16"], 2), "T64", round(r["cociente_T64"], 2))
    (Path(__file__).resolve().parent.parent / "results/f1_adaptativo.json").write_text(json.dumps({"marcas": MARCAS.tolist(), "celdas": R}, indent=1) + "\n")
