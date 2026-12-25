"""Comprobaciones numéricas previas a las demostraciones de la Fase 2 (regla 3: falsar antes de demostrar).

    python experiments/f2_ley_k.py      # escribe results/f2_ley_k.json
"""
import json
from pathlib import Path

import numpy as np
from scipy import integrate, special, stats

R = {}


def medias_orden(T, k):
    """E Z_(i) (i-ésima mayor de T normales), i = 1..k+1, por cuadratura."""
    x = np.linspace(-9, 9, 40001)
    lf, ls, lp = stats.norm.logcdf(x), stats.norm.logsf(x), stats.norm.logpdf(x)
    i = np.arange(1, k + 2)[:, None]
    lc = special.gammaln(T + 1) - special.gammaln(i) - special.gammaln(T - i + 1)
    return integrate.simpson(x * np.exp(lc + (T - i) * lf + (i - 1) * ls + lp), x=x, axis=1)


# 1. k* = primer k con sum_{i<=k} i(e_i - e_{i+1}) > delta/B: contra búsqueda directa, en secuencias al azar
rng, fallos = np.random.default_rng(0), 0
for _ in range(20000):
    n = int(rng.integers(3, 40))
    e = np.sort(rng.standard_t(3, n))[::-1]
    B, d = rng.uniform(0.05, 1), rng.exponential(1)
    k = np.arange(1, n + 1)
    f = -B * np.cumsum(e) / k - (1 - 1 / k) * d
    D = np.cumsum(k[:-1] * (e[:-1] - e[1:]))
    r = int(np.argmax(B * D > d)) + 1 if np.any(B * D > d) else n
    fallos += f[r - 1] > f.min() + 1e-12
R["regla_exacta"] = {"casos": 20000, "fallos": int(fallos)}

# 2. normal: espaciamientos normalizados crecientes, y aproximación de cola exponencial
R["normal"] = {}
for T in (10, 100, 1000, 10000):
    e = medias_orden(T, 50 if T > 50 else T - 1)
    s = np.arange(1, len(e)) * (e[:-1] - e[1:])
    b = np.cumsum(s)
    R["normal"][T] = {"e1": float(e[0]), "espaciamientos_crecientes": bool(np.all(np.diff(s) > 0)), "primer_espaciamiento": float(s[0]),
                      "raiz_teorica": float(1 / np.sqrt(2 * np.log(T))),
                      "coste_k10": float(e[0] - e[:10].mean()) if len(e) > 10 else None, "(H10-1)*primer": float((np.sum(1 / np.arange(1, 11)) - 1) * s[0]),
                      "k_optimo_segun_delta_sobre_B_sigma": {str(q): int(np.argmax(b > q)) + 1 if np.any(b > q) else f">{len(b)}" for q in (0.1, 0.3, 1.0, 3.0, 10.0)}}

# 3. simulación del modelo: riesgo de la media de k frente a la fórmula
T, tau, s, de = 1000, 1.0, 1.5, 0.8
sg = np.hypot(tau, s)
e = medias_orden(T, 30)
R["simulacion"] = {}
L2 = rng.standard_normal((20000, T))
y = L2 + s * rng.standard_normal(L2.shape)
q = np.argsort(y, 1)[:, :30]
c = np.take_along_axis(L2, q, 1)
for k in (1, 5, 30):
    m = c[:, :k].mean(1)
    R["simulacion"][k] = {"simulado": float(m.mean()), "ee": float(m.std() / np.sqrt(len(m))), "formula": float(-tau**2 / sg * e[:k].mean())}

# 4. dividendo logarítmico: log media exp(-l) + media l >= log(1 + c_M V), con M = max(media - l) por fila... se busca un contraejemplo
peor = np.inf
for _ in range(200000):
    n = int(rng.integers(2, 12))
    l = rng.exponential(rng.uniform(0.01, 5), n)
    x = l.mean() - l
    M = -x.min()  # l - media <= M
    cM = (np.exp(-M) - 1 + M) / M**2
    peor = min(peor, np.log(np.mean(np.exp(x))) - np.log1p(cM * x.var()))
R["dividendo_log"] = {"casos": 200000, "peor_holgura": float(peor)}
print(json.dumps(R, indent=1))
(Path(__file__).resolve().parent.parent / "results/f2_ley_k.json").write_text(json.dumps(R, indent=1) + "\n")
