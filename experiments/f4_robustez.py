"""Análisis POSTERIOR (exploratorio): contesta a las objeciones de la revisión adversarial sobre los conjuntos reservados.

1. Sesgo de min_T: el T ideal se elige con la mitad de las repeticiones y se mide con la otra mitad.
2. Una referencia más dura que el T fijo: el mejor T de CADA repetición, mirando el test.
3. Caruana mejorado: biblioteca recortada a las 100 mejores, inicio ordenado y 10 bolsas.
4. Curva según k y regla exacta del teorema 3 con sus ingredientes medidos.
    TABREPO=carpeta python experiments/f4_robustez.py     # escribe results/f4_robustez.json
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import f4_confirmatorio as f4
import numpy as np
from scipy.stats import binomtest, spearmanr

cv, el, tr = f4.cv, f4.el, f4.tr
KS = np.array([1, 2, 3, 5, 8, 10, 15, 20, 30, 50, 75, 100, 150, 200])
CELDAS = (("100", 100, 100, 20), ("400", 400, 50, 10), ("toda", f4.MAX_VAL, 20, 5))  # nombre, filas, repeticiones, repeticiones de Caruana
BOLSAS, PASOS, POZO = 10, 50, 100


def caruana_mejorado(Q, tipo, rng):
    """`Q`: las mejores en validación, ya ordenadas. Cada bolsa ve la mitad; empieza por la media de las N mejores con N elegido en validación."""
    out = []
    for _ in range(BOLSAS):
        b = np.sort(rng.choice(len(Q), max(1, len(Q) // 2), replace=False))
        q = Q[b]
        ini = np.cumsum(q[:25], 0) / np.arange(1, min(25, len(q)) + 1)[:, None]
        n = int(np.argmin(el.perdida(ini, tipo).mean(1))) + 1
        s, suma = list(range(n)), q[:n].sum(0)
        for k in range(n + 1, PASOS + 1):
            j = int(np.argmin(el.perdida((suma + q) / k, tipo).mean(1)))
            s.append(j)
            suma = suma + q[j]
        out.append(b[s])
    return np.concatenate(out)


def conjunto(d):
    D = f4.Path(os.environ["TABREPO"])
    P, y, fam, nom, tipo = tr.carga(D, d)
    PT, yt, _, _, _ = tr.carga(D, d, "test")
    Q = el.representa(P, y, tipo)
    QT = (PT - yt) / y.std() if tipo == "regresion" else el.representa(PT, yt, tipo)
    del P, PT
    X, w = el.perdida(Q, tipo), cv.pesos_por_familia(fam)
    r = el.perdida(QT, tipo).mean(1)
    n, marg = X.shape[1], cv.margen(X.mean(1), w)
    out = {"margen": marg, "tipo": tipo}
    for celda, m, repl, rcar in CELDAS:
        if celda == "400" and n < 800:
            continue
        m = min(m, n)
        rng = np.random.default_rng(tr.semilla(d, "f4r-" + celda))
        una, k20, ks, val, car, car2, k20c, teo = [], [], [], [], [], [], [], []
        for b in range(repl):
            S = rng.permutation(n)[:m]
            s = rng.choice(len(w), f4.T, p=w)
            s = s[np.sort(np.unique(s, return_index=True)[1])]
            v, rs = X[np.ix_(s, S)].mean(1), r[s]
            marcas = np.minimum(f4.MARCAS, len(s))
            o = [np.argsort(v[:t], kind="stable") for t in marcas]
            fin = np.argsort(v, kind="stable")
            una.append([rs[a[0]] for a in o])
            k20.append([el.perdida(QT[s[a[:20]]].mean(0), tipo).mean() for a in o])
            ac = np.cumsum(QT[s[fin[:KS[-1]]]], 0)
            ks.append([el.perdida(ac[min(k, len(ac)) - 1] / min(k, len(ac)), tipo).mean() for k in KS])
            # ingredientes del teorema 3, medidos en el test sobre las 50 mejores: pendiente B, espaciamientos y dividendo delta
            t50 = fin[:50]
            B = np.polyfit(v[t50], rs[t50], 1)[0] if np.ptp(v[t50]) > 0 else 0.0
            delta = (rs[t50[:20]].mean() - ks[-1][list(KS).index(20)]) / (1 - 1 / 20)
            teo.append([B, delta])
            val.append(np.sort(v)[: KS[-1] + 1])
            if b < rcar:
                QS = Q[np.ix_(s, S)]
                car.append(el.perdida(QT[s[el.caruana(QS, tipo, PASOS)]].mean(0), tipo).mean())
                pozo = fin[:POZO]
                car2.append(el.perdida(QT[s[pozo[caruana_mejorado(QS[pozo], tipo, rng)]]].mean(0), tipo).mean())
                k20c.append(k20[-1][-1])
        una, k20 = np.array(una), np.array(k20)
        lar = min(map(len, val))
        esp = np.mean([x[:lar] for x in val], 0)
        B, delta = np.mean(teo, 0)
        D_ = np.cumsum(np.arange(1, lar) * np.diff(esp)) * B
        kteo = int(np.argmax(D_ >= delta)) + 1 if B > 0 and (D_ >= delta).any() else lar - 1
        a, c = np.arange(repl) % 2 == 0, np.arange(repl) % 2 == 1
        cruz = lambda M: np.mean([M[q].mean(0)[M[p].mean(0).argmin()] for p, q in ((a, c), (c, a))])
        out[celda] = {"una_final": una[:, -1].mean(), "k20_final": k20[:, -1].mean(), "ideal": una.mean(0).min(), "ideal_cruzada": cruz(una), "k20_ideal_cruzada": cruz(k20),
                      "ideal_por_repeticion": una.min(1).mean(), "ks": np.mean(ks, 0).tolist(), "caruana": np.mean(car), "caruana_mejorado": np.mean(car2), "k20_mismas": np.mean(k20c),
                      "B": B, "delta": delta, "k_teoria": max(1, kteo)}
    return d, out


if __name__ == "__main__":
    R0 = json.loads((f4.RAIZ / "results/f4_confirmacion.json").read_text())
    with ProcessPoolExecutor(4) as ex:
        R = dict(ex.map(conjunto, sorted(R0["conjuntos"], key=lambda d: -R0["conjuntos"][d]["filas"])))
    S = {}
    for c, *_ in CELDAS:
        q = [r for r in R.values() if c in r]
        g = lambda k: np.array([r[c][k] / r["margen"] for r in q])
        ot, otk = g("una_final") - g("ideal_cruzada"), g("k20_final") - g("k20_ideal_cruzada")
        K = np.array([np.array(r[c]["ks"]) / r["margen"] for r in q])
        kbest, kteo = KS[K.argmin(1)], np.array([r[c]["k_teoria"] for r in q])
        prev = int(np.sum(ot >= 0.1))
        S[c] = {"n": len(q), "ot_cruzado": {"mediana": float(np.median(ot)), "prevalencia": prev, "p_mas_del_10": float(binomtest(prev, len(q), 0.1, alternative="greater").pvalue)},
                "ot_k20_menos_una_cruzado": f4.signo(otk - ot), "k20_menos_ideal": f4.signo(g("k20_final") - g("ideal")), "k20_menos_ideal_cruzada": f4.signo(g("k20_final") - g("ideal_cruzada")),
                "k20_menos_ideal_por_repeticion": f4.signo(g("k20_final") - g("ideal_por_repeticion")),
                "k20_menos_caruana": f4.signo(g("k20_mismas") - g("caruana")), "k20_menos_caruana_mejorado": f4.signo(g("k20_mismas") - g("caruana_mejorado")),
                "caruana_mejorado_menos_una": f4.signo(g("caruana_mejorado") - g("una_final")),
                "curva_k": {"k": KS.tolist(), "cuartiles": np.quantile(K - g("ideal")[:, None], [0.25, 0.5, 0.75], 0).tolist()},
                "k_mejor_mediano": float(np.median(kbest)), "k_teoria_mediano": float(np.median(kteo)), "spearman_k": [float(x) for x in spearmanr(kteo, kbest)],
                "arrepentimiento_k_teoria": float(np.median([np.interp(np.log(min(k, 200)), np.log(KS), x) - x.min() for k, x in zip(kteo, K)])),
                "arrepentimiento_k20": float(np.median(K[:, list(KS).index(20)] - K.min(1))),
                "pct_caruana_mejorado_frente_a_una": 100 * float(np.median([r[c]["caruana_mejorado"] / r[c]["una_final"] - 1 for r in q]))}
    # H2 y H5 si los excluidos contaran como derrotas
    n0, sc = len(R0["excluidos"]), R0["analisis"]["azar_100_test"]["k20_frente_a"]
    S["excluidos_como_derrota"] = {k: {"gana": sc[k]["gana"], "n": sc[k]["n"] + n0, "p": float(binomtest(sc[k]["gana"], sc[k]["n"] + n0, 0.5, alternative="greater").pvalue)} for k in ("parada_ideal", "caruana_50")}
    (f4.RAIZ / "results/f4_robustez.json").write_text(json.dumps({"resumen": S, "conjuntos": R}, indent=1) + "\n")
    for c, v in S.items():
        for k, x in v.items():
            print(c, k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in x.items() if a not in ("ic95_mediana", "p_wilcoxon")} if isinstance(x, dict) else x)
