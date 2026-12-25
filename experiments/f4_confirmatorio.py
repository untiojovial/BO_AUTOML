"""Evaluación confirmatoria. Protocolo: docs/PROTOCOL_EXPERIMENTS.md. Con «desarrollo» es el ensayo; con «confirmacion», la prueba.

    TABREPO=carpeta python experiments/f4_confirmatorio.py desarrollo|confirmacion     # escribe results/f4_<grupo>.json
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy.stats import binomtest, wilcoxon

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))
import f1_busqueda as bo
from automloverfit import curvas as cv
from automloverfit import elegir as el
from automloverfit import tabrepo as tr

T, T_BO, REPL, REPL_BO, REPL_TODA, RIESGO, K = 1000, 200, 40, 16, 10, 2000, 20
MAX_VAL = 4000  # filas de validación, como mucho, en la celda «azar_toda»
CELDAS = ("azar_100_test", "gp_ei_100_test", "azar_toda_test", "azar_400_test", "azar_100_oof", "gp_ei_100_oof", "azar_400_oof")
RELEVANTE = -0.05  # diferencia mediana mínima, en unidades del margen, para dar una hipótesis por confirmada
MARCAS = np.unique(np.round(np.geomspace(1, T, 30)).astype(int))
MARCAS_BO = np.unique(np.round(np.geomspace(1, T_BO, 20)).astype(int))


def truncado(P):
    """Fracción de configuraciones con todas las predicciones a cero: archivo incompleto en origen."""
    return float(np.mean(~np.any(P.reshape(len(P), -1), axis=1)))


def evalua(Q, X, zonas, fam, s, S, marcas, tipo, rng, completo):
    """Aplica cada regla viendo solo las filas S de (Q, X) y mide su riesgo en cada zona (Q', X', filas).

    `s`: configuraciones en el orden en que se probaron, sin repetir. Devuelve un diccionario regla -> riesgo por zona.
    """
    XS, QS = X[np.ix_(s, S)], Q[np.ix_(s, S)]
    v = XS.mean(1)
    o = [np.argsort(v[:t], kind="stable") for t in marcas]
    fin = np.argsort(v, kind="stable")
    car = el.caruana(QS, tipo, 50)
    una, mez = {}, {f"k{k}": fin[:k] for k in (5, 10, 50, 100)} | {"caruana_50": car}
    if completo:
        una = el.reglas(XS, fam[s], rng, marcas)
        q, k = el.cuantas(QS, XS, fam[s], tipo)
        mez |= {"guard_k": q[:k], "media_de_todas": np.arange(len(s))}
        w = el.stacking(QS, tipo)
    out = []
    for QR, XR, B in zonas:
        QB, r = QR[np.ix_(s, B)], XR[np.ix_(s, B)].mean(1)
        mezcla = lambda i: el.perdida(QB[i].mean(0), tipo).mean()
        z = {"una": [r[a[0]] for a in o], "k20": [mezcla(a[:K]) for a in o]}
        z |= {k: r[j] for k, j in una.items()} | {k: mezcla(i) for k, i in mez.items()}
        if completo:
            z["stacking"] = el.perdida(w @ QB, tipo).mean()
        out.append(z)
    return out


def para_makarova(X, s, S, brecha):
    """La mejor en el primer t en que la cota del arrepentimiento restante baja del error típico de su validación."""
    XS = X[np.ix_(s, S)]
    v = XS.mean(1)
    for t in sorted(brecha):
        j = int(np.argmin(v[:t]))
        if brecha[t] <= XS[j].std() / np.sqrt(len(S)) / max(v[j], 1e-9):  # la búsqueda trabaja con el logaritmo de la pérdida
            break
    else:
        j = int(np.argmin(v))
    return s[j]


def conjunto(d):
    D = Path(os.environ["TABREPO"])
    P, y, fam, nom, tipo = tr.carga(D, d)
    PT, yt, _, nom2, _ = tr.carga(D, d, "test")
    z = max(truncado(P), truncado(PT))
    if z > 0.02:
        return d, {"excluido": z}
    assert np.array_equal(nom, nom2)
    Q = el.representa(P, y, tipo)
    QT = (PT - yt) / y.std() if tipo == "regresion" else el.representa(PT, yt, tipo)  # misma escala que en validación
    del P, PT
    X, XT, w = el.perdida(Q, tipo), el.perdida(QT, tipo), cv.pesos_por_familia(fam)
    n, test = X.shape[1], (QT, XT, np.arange(QT.shape[1]))
    out = {"tipo": tipo, "filas": n, "filas_test": QT.shape[1], "margen": cv.margen(X.mean(1), w)}
    H = json.loads((D / "hiperparametros.json").read_text())
    con = np.flatnonzero([x in H for x in nom])
    A = bo.atributos(nom[con], fam[con], H)
    a2 = (A**2).sum(1)
    D2 = np.maximum(a2[:, None] + a2 - 2 * A @ A.T, 0)
    wb = cv.pesos_por_familia(fam[con])
    wb = wb / wb.sum()
    for celda, m, repl, marcas in (("azar_100", 100, REPL, MARCAS), ("azar_400", 400, REPL, MARCAS), ("gp_ei_100", 100, REPL_BO, MARCAS_BO),
                                   ("azar_toda", min(n, MAX_VAL), REPL_TODA, MARCAS)):
        if celda == "azar_400" and n < 800:
            continue
        rng, R = np.random.default_rng(tr.semilla(d, "f4-" + celda)), []
        for _ in range(repl):
            o = rng.permutation(n)
            S, zonas = o[:m], [test]
            if celda != "azar_toda":
                zonas.append((Q, X, o[m:][:RIESGO]))
            if celda == "gp_ei_100":
                g = {}
                s = con[bo.gp_ei(X[np.ix_(con, S)].mean(1), D2, wb, rng, g)]
            else:
                s = rng.choice(len(w), T, p=w)
                s = s[np.sort(np.unique(s, return_index=True)[1])]
            r = evalua(Q, X, zonas, fam, s, S, np.minimum(marcas, len(s)), tipo, rng, celda in ("azar_100", "azar_400"))
            if celda == "gp_ei_100":
                j = para_makarova(X, s, S, g)
                for x, (_, XR, B) in zip(r, zonas):
                    x["makarova"] = XR[j, B].mean()
            R.append(r)
        for i, zona in enumerate(("test", "oof")[: len(R[0])]):
            out[f"{celda}_{zona}"] = {k: np.mean([r[i][k] for r in R], 0).tolist() for k in R[0][i]}
    return d, out


def signo(x):
    """Diferencias por conjunto (negativo = gana el primero): prueba exacta del signo, de una cola."""
    x = np.asarray(x)
    b = np.random.default_rng(0).integers(0, len(x), (4000, len(x)))
    return {"n": len(x), "gana": int(np.sum(x < 0)), "mediana": float(np.median(x)), "media": float(x.mean()),
            "ic95_mediana": np.quantile(np.median(x[b], 1), [0.025, 0.975]).tolist(),
            "p_signo": float(binomtest(int(np.sum(x < 0)), len(x), 0.5, alternative="greater").pvalue),
            "p_wilcoxon": float(wilcoxon(x, alternative="less").pvalue)}


def holm(p):
    o = sorted(p, key=p.get)
    out, ant = {}, 0.0
    for i, k in enumerate(o):
        ant = max(ant, min(1.0, (len(p) - i) * p[k]))
        out[k] = ant
    return out


def analiza(R, celda):
    """Todas las diferencias, en unidades del margen de cada conjunto. `parada_ideal` = una sola con el mejor T a posteriori."""
    R = {d: r for d, r in R.items() if celda in r}
    g = lambda k: np.array([(np.array(r[celda][k])) / r["margen"] for r in R.values()])
    una, k20 = g("una"), g("k20")
    val = {k: g(k) for k in next(iter(R.values()))[celda] if k not in ("una", "k20")}
    val |= {"sin_parada": una[:, -1], "parada_ideal": una.min(1), "k20": k20[:, -1]}
    ot, otk = una[:, -1] - una.min(1), k20[:, -1] - k20.min(1)
    return {"n": len(R), "ot_una": {"mediana": float(np.median(ot)), "prevalencia": int(np.sum(ot >= 0.1)), "p_mas_del_10": float(binomtest(int(np.sum(ot >= 0.1)), len(ot), 0.1, alternative="greater").pvalue)},
            "ot_k20": {"mediana": float(np.median(otk)), "prevalencia": int(np.sum(otk >= 0.1))}, "ot_k20_menos_una": signo(otk - ot),
            "k20_frente_a": {k: signo(val["k20"] - v) for k, v in val.items() if k != "k20"},
            "frente_a_sin_parada": {k: {"mediana": float(np.median(v - val["sin_parada"])), "media": float(np.mean(v - val["sin_parada"])), "gana": int(np.sum(v < val["sin_parada"]))} for k, v in val.items() if k != "sin_parada"}}


def hipotesis(A):
    """Todas se miden en el test exterior."""
    a, b, c = A["azar_100_test"], A["gp_ei_100_test"], A["azar_toda_test"]
    G = [a["k20_frente_a"][k] for k in ("guard_rademacher", "guard_bootstrap", "guard_k")]
    peor = {"p_signo": max(x["p_signo"] for x in G), "mediana": max(x["mediana"] for x in G)}
    p = {"H1": {"p_signo": a["ot_una"]["p_mas_del_10"], "mediana": None}, "H2": a["k20_frente_a"]["parada_ideal"], "H3": a["ot_k20_menos_una"], "H4": peor,
         "H5": a["k20_frente_a"]["caruana_50"], "H6": b["k20_frente_a"]["parada_ideal"], "H7": c["k20_frente_a"]["sin_parada"]}
    h = holm({k: v["p_signo"] for k, v in p.items()})
    return {k: {"p": v["p_signo"], "p_holm": h[k], "efecto_mediano": v["mediana"],
                "se_confirma": bool(h[k] < 0.05 and (v["mediana"] is None or v["mediana"] <= RELEVANTE))} for k, v in p.items()}


if __name__ == "__main__":
    grupo = sys.argv[1]
    G = json.loads((RAIZ / "results/e1_conjuntos.json").read_text())[grupo]
    with ProcessPoolExecutor(4) as ex:
        R = dict(ex.map(conjunto, G))
    fuera = {d: r["excluido"] for d, r in R.items() if "excluido" in r}
    R = {d: r for d, r in R.items() if d not in fuera}
    A = {c: analiza(R, c) for c in CELDAS}
    H = hipotesis(A)
    (RAIZ / f"results/f4_{grupo}.json").write_text(json.dumps({"grupo": grupo, "excluidos": fuera, "hipotesis": H, "analisis": A, "conjuntos": R}, indent=1) + "\n")
    print("excluidos", fuera)
    for c, a in A.items():
        print(c, a["n"], "OT una", a["ot_una"], "OT k20", a["ot_k20"])
        for k, v in a["k20_frente_a"].items():
            print(f"   k20 - {k:22s} mediana {v['mediana']:+.3f} media {v['media']:+.3f} gana {v['gana']}/{v['n']}")
    for k, v in H.items():
        print(k, v)
