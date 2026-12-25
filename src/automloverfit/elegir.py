"""Reglas para elegir configuración o mezcla a partir de una única muestra de validación.

Representación común: `Q` (configuraciones, filas) es la probabilidad dada a la clase correcta (clasificación) o el error
(predicción - y)/sd(y) (regresión). Una mezcla con pesos w da w@Q en ambos casos, así que nada más depende del tipo de problema.
"""
import numpy as np

from . import curvas as cv
from .tabrepo import EPS


def representa(P, y, tipo):
    if tipo == "regresion":
        return (P - y) / y.std()
    if tipo == "binario":
        return np.where(y > 0.5, P, 1 - P)
    Q = np.clip(P, 1e-15, None)
    return np.take_along_axis(Q, y.astype(int)[None, :, None], 2)[:, :, 0] / Q.sum(2)


def perdida(q, tipo):
    return q**2 if tipo == "regresion" else -np.log(np.clip(q, EPS, 1))


def caruana(Q, tipo, pasos):
    """Selección voraz con reemplazo. Devuelve los índices elegidos; la mezcla tras M pasos es la media de los M primeros."""
    s, suma = [], np.zeros(Q.shape[1])
    for k in range(1, pasos + 1):
        j = int(np.argmin(perdida((suma + Q) / k, tipo).mean(1)))
        s.append(j)
        suma = suma + Q[j]
    return np.array(s)


def stacking(Q, tipo, pasos=300):
    """Mínimo de la pérdida de validación sobre las combinaciones convexas (EM en clasificación, gradiente exponencial en regresión)."""
    w = np.full(len(Q), 1 / len(Q))
    if tipo != "regresion":
        Q = np.clip(Q, EPS, 1)
        for _ in range(pasos):
            w = w * (Q / (w @ Q)).mean(1)
        return w / w.sum()
    paso = 1.0 / max(np.quantile((Q**2).mean(1), 0.5), 1e-12)
    for _ in range(pasos):
        g = 2 * Q @ (w @ Q) / Q.shape[1]
        w = w * np.exp(-paso * (g - g.min()))
        w /= w.sum()
    return w


def rademacher(E, rng, orden_t, sorteos=200):
    """Anchura de Rademacher de las t primeras configuraciones, para cada t: media sobre signos de max_j <signo, E_j>/m."""
    z = E @ rng.choice([-1.0, 1.0], (E.shape[1], sorteos)) / E.shape[1]
    return np.maximum.accumulate(z, 0).mean(1)[orden_t - 1]


def reglas(X, fam, rng, marcas, boot=100):
    """X: pérdidas (configuraciones en el orden en que se probaron, filas de validación). Devuelve {regla: índice elegido}."""
    n, m = X.shape
    v = X.mean(1)
    comun = X.mean(0)
    E = X - comun
    E = E - E.mean(1, keepdims=True)
    lider = np.array([int(np.argmin(v[:t])) for t in marcas])
    out = {"sin_parada": int(lider[-1])}
    # GUARD espectral: mínimo de (mejor validación + complejidad de Rademacher empírica de los residuos)
    out["guard_rademacher"] = int(lider[np.argmin(v[lider] + rademacher(E, rng, marcas))])
    # GUARD por remuestreo: elige con una muestra bootstrap y mide fuera de ella
    c = rng.multinomial(m, np.full(m, 1 / m), boot).T
    fuera = (c == 0).astype(float)
    vb, rb = X @ c / m, X @ fuera / np.maximum(fuera.sum(0), 1)
    curva = np.empty(len(marcas))
    for k, t in enumerate(marcas):
        g = np.argmin(vb[:t], 0)
        curva[k] = rb[g, np.arange(boot)].mean()
    out["guard_bootstrap"] = int(lider[np.argmin(curva)])
    # penalización por el error típico de cada configuración, descontada la parte común
    s2 = (E**2).mean(1)
    out["penaliza_error_tipico"] = int(np.argmin(v + np.sqrt(s2 / m)))
    # contracción bayesiana empírica hacia la media de la familia
    z = v.copy()
    for f in np.unique(fam):
        q = fam == f
        if q.sum() > 2 and v[q].var() > 0:
            fm = E[q] - E[q].mean(0)
            z[q] = v[q].mean() + max(0.0, 1 - (fm**2).mean() / m / v[q].var()) * (v[q] - v[q].mean())
    out["contraccion_familia"] = int(np.argmin(z))
    # Thresholdout: la mitad propone y la otra solo se consulta si discrepan
    a, b = X[:, : m // 2].mean(1), X[:, m // 2:].mean(1)
    tau = float(np.median(np.sqrt(s2 / (m // 2))))
    d = np.abs(a - b) > tau + rng.laplace(0, tau / 2, n)
    out["thresholdout"] = int(np.argmin(np.where(d, b + rng.laplace(0, tau / 4, n), a)))
    return out


def cuantas(Q, X, fam, tipo, kmax=100):
    """GUARD-k: cuántas de las mejores promediar, usando solo la validación. Devuelve (orden de las mejores, k).

    Minimiza la pérdida de validación de la media de las k mejores más el optimismo que mete haberlas elegido:
    media de (1 - B_f)(media de la familia - pérdida observada), con B_f = varianza verdadera / varianza observada.
    """
    v, m = X.mean(1), X.shape[1]
    E = X - X.mean(0)
    opt = np.zeros(len(v))
    for f in np.unique(fam):
        q = fam == f
        if q.sum() > 2 and v[q].var() > 0:
            F = E[q] - E[q].mean(0)
            F = F - F.mean(1, keepdims=True)
            B = max(0.0, 1 - (F**2).mean() / m / v[q].var())
            opt[q] = (1 - B) * (v[q].mean() - v[q])
    o = np.argsort(v, kind="stable")[:kmax]
    k = np.arange(1, len(o) + 1)
    r = perdida(np.cumsum(Q[o], 0) / k[:, None], tipo).mean(1) + np.cumsum(opt[o]) / k
    return o, int(np.argmin(r)) + 1
