"""Análisis POSTERIOR (exploratorio): *overtuning* sin el ruido del orden de búsqueda, en los conjuntos reservados.

min_T sobre medias ruidosas infla el OT. Aquí la media sobre los sorteos es exacta (curvas.curva), con 400 particiones de validación, y además se
cruza: el T ideal se elige con la mitad de las particiones y se mide con la otra.
    TABREPO=carpeta python experiments/f4_ot_exacto.py     # escribe results/f4_ot_exacto.json
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import f4_confirmatorio as f4
import numpy as np
from scipy.stats import binomtest

cv, el, tr = f4.cv, f4.el, f4.tr
PART = 400


def ot(C, marg):
    """C: (T, particiones). Devuelve OT directo y cruzado."""
    a, b = C[:, ::2].mean(1), C[:, 1::2].mean(1)
    c = C.mean(1)
    return {"directo": float((c[-1] - c.min()) / marg), "cruzado": float(np.mean([a[-1] - a[b.argmin()], b[-1] - b[a.argmin()]]) / marg), "ideal": float(c.min()), "final": float(c[-1]), "T_ideal": int(cv.T_REJILLA[c.argmin()])}


def conjunto(d):
    D = f4.Path(os.environ["TABREPO"])
    P, y, fam, _, tipo = tr.carga(D, d)
    PT, yt, _, _, _ = tr.carga(D, d, "test")
    X = el.perdida(el.representa(P, y, tipo), tipo)
    r = el.perdida((PT - yt) / y.std() if tipo == "regresion" else el.representa(PT, yt, tipo), tipo).mean(1)
    w, n, tot = cv.pesos_por_familia(fam), X.shape[1], X.sum(1)
    marg, rng, out = cv.margen(X.mean(1), w), np.random.default_rng(tr.semilla(d, "f4-exacto")), {}
    for m in (100, 400):
        if n < 2 * m:
            continue
        M = np.zeros((n, PART), np.float32)
        for b in range(PART):
            M[rng.choice(n, m, replace=False), b] = 1
        v = X @ M
        out[f"{m}_test"] = ot(cv.curva(v / m, np.repeat(r[:, None], PART, 1), w), marg)
        out[f"{m}_oof"] = ot(cv.curva(v / m, (tot[:, None] - v) / (n - m), w), marg)
    return d, out


if __name__ == "__main__":
    R0 = json.loads((f4.RAIZ / "results/f4_confirmacion.json").read_text())["conjuntos"]
    with ProcessPoolExecutor(4) as ex:
        R = dict(ex.map(conjunto, sorted(R0, key=lambda d: -R0[d]["filas"])))
    S = {}
    for c in ("100_test", "400_test", "100_oof", "400_oof"):
        q = [d for d in R if c in R[d]]
        S[c] = {"n": len(q)}
        for t in ("directo", "cruzado"):
            x = np.array([R[d][c][t] for d in q])
            p = int(np.sum(x >= 0.1))
            S[c][t] = {"mediana": float(np.median(x)), "prevalencia": p, "p_mas_del_10": float(binomtest(p, len(q), 0.1, alternative="greater").pvalue)}
        k20 = np.array([(R0[d][f"azar_{c}"]["k20"][-1] - R[d][c]["ideal"]) / R0[d]["margen"] for d in q])
        S[c]["T_ideal_cuartiles"] = np.quantile([R[d][c]["T_ideal"] for d in q], [0.25, 0.5, 0.75]).tolist()
        S[c]["k20_menos_ideal"] = f4.signo(k20)
        print(c, S[c])
    (f4.RAIZ / "results/f4_ot_exacto.json").write_text(json.dumps({"particiones": PART, "resumen": S, "conjuntos": R}, indent=1) + "\n")
