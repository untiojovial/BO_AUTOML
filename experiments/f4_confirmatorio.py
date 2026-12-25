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

MS, T, T_BO, REPL, REPL_BO, RIESGO, K = (100, 400), 1000, 200, 40, 16, 2000, 20
MARCAS = np.unique(np.round(np.geomspace(1, T, 30)).astype(int))
MARCAS_BO = np.unique(np.round(np.geomspace(1, T_BO, 20)).astype(int))


def truncado(P):
    """Fracción de configuraciones con todas las predicciones a cero: archivo incompleto en origen."""
    return float(np.mean(~np.any(P.reshape(len(P), -1), axis=1)))


def evalua(Q, X, fam, s, S, B, marcas, tipo, rng, completo):
    """Riesgo en B de cada regla que solo ve S. `s`: configuraciones en el orden en que se probaron (sin repetir)."""
    XS, QS, QB = X[np.ix_(s, S)], Q[np.ix_(s, S)], Q[np.ix_(s, B)]
    r, v = X[np.ix_(s, B)].mean(1), XS.mean(1)
    mezcla = lambda i: el.perdida(QB[i].mean(0), tipo).mean()
    out = {"una": [], "k20": []}
    for t in marcas:
        o = np.argsort(v[:t], kind="stable")
        out["una"].append(r[o[0]])
        out["k20"].append(mezcla(o[:K]))
    o = np.argsort(v, kind="stable")
    for k in (5, 10, 50, 100):
        out[f"k{k}"] = mezcla(o[:k])
    c = el.caruana(QS, tipo, 50)
    out["caruana_50"] = mezcla(c)
    if completo:
        for a, j in el.reglas(XS, fam[s], rng, marcas).items():
            out[a] = r[j]
        q, k = el.cuantas(QS, XS, fam[s], tipo)
        out["guard_k"] = mezcla(q[:k])
        out["stacking"] = el.perdida(el.stacking(QS, tipo) @ QB, tipo).mean()
        out["media_de_todas"] = mezcla(np.arange(len(s)))
    return out


def conjunto(d):
    D = Path(os.environ["TABREPO"])
    P, y, fam, nom, tipo = tr.carga(D, d)
    z = truncado(P)
    if z > 0.02:
        return d, {"excluido": z}
    Q = el.representa(P, y, tipo)
    del P
    X, w = el.perdida(Q, tipo), cv.pesos_por_familia(fam)
    n = X.shape[1]
    out = {"tipo": tipo, "filas": n, "margen": cv.margen(X.mean(1), w)}
    H = json.loads((D / "hiperparametros.json").read_text())
    con = np.flatnonzero([x in H for x in nom])
    A = bo.atributos(nom[con], fam[con], H)
    a2 = (A**2).sum(1)
    D2 = np.maximum(a2[:, None] + a2 - 2 * A @ A.T, 0)
    wb = cv.pesos_por_familia(fam[con])
    wb = wb / wb.sum()
    for m in MS:
        if n < 2 * m:
            continue
        for modo, repl, marcas in (("azar", REPL, MARCAS), ("gp_ei", REPL_BO, MARCAS_BO)):
            if modo == "gp_ei" and m != MS[0]:
                continue
            rng = np.random.default_rng(tr.semilla(d, f"f4-{modo}-{m}"))
            R = []
            for _ in range(repl):
                o = rng.permutation(n)
                S, B = o[:m], o[m:][:RIESGO]
                if modo == "azar":
                    s = rng.choice(len(w), T, p=w)
                    s = s[np.sort(np.unique(s, return_index=True)[1])]
                else:
                    s = con[bo.gp_ei(X[np.ix_(con, S)].mean(1), D2, wb, rng)]
                R.append(evalua(Q, X, fam, s, S, B, np.minimum(marcas, len(s)), tipo, rng, modo == "azar"))
            out[f"{modo}_{m}"] = {k: np.mean([r[k] for r in R], 0).tolist() for k in R[0]}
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
    a, b = A["azar_100"], A["gp_ei_100"]
    p = {"H1": a["ot_una"]["p_mas_del_10"], "H2": a["k20_frente_a"]["parada_ideal"]["p_signo"], "H3": a["ot_k20_menos_una"]["p_signo"],
         "H4": max(a["k20_frente_a"][k]["p_signo"] for k in ("guard_rademacher", "guard_bootstrap", "guard_k")),
         "H5": a["k20_frente_a"]["caruana_50"]["p_signo"], "H6": b["k20_frente_a"]["parada_ideal"]["p_signo"]}
    h = holm(p)
    return {k: {"p": p[k], "p_holm": h[k], "se_confirma": bool(h[k] < 0.05)} for k in p}


if __name__ == "__main__":
    grupo = sys.argv[1]
    G = json.loads((RAIZ / "results/e1_conjuntos.json").read_text())[grupo]
    with ProcessPoolExecutor(4) as ex:
        R = dict(ex.map(conjunto, G))
    fuera = {d: r["excluido"] for d, r in R.items() if "excluido" in r}
    R = {d: r for d, r in R.items() if d not in fuera}
    A = {c: analiza(R, c) for c in ("azar_100", "azar_400", "gp_ei_100")}
    H = hipotesis(A)
    (RAIZ / f"results/f4_{grupo}.json").write_text(json.dumps({"grupo": grupo, "excluidos": fuera, "hipotesis": H, "analisis": A, "conjuntos": R}, indent=1) + "\n")
    print("excluidos", fuera)
    for c, a in A.items():
        print(c, a["n"], "OT una", a["ot_una"], "OT k20", a["ot_k20"])
        for k, v in a["k20_frente_a"].items():
            print(f"   k20 - {k:22s} mediana {v['mediana']:+.3f} media {v['media']:+.3f} gana {v['gana']}/{v['n']}")
    for k, v in H.items():
        print(k, v)
