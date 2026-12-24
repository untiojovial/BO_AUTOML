"""Prueba de fuego E1. Protocolo: docs/E1_PROTOCOL.md (congelado antes de descargar las predicciones).

    TABREPO=carpeta python experiments/e1_fuego.py      # escribe results/e1_fuego.json
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy.stats import rankdata, spearmanr

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))
from automloverfit import curvas as cv
from automloverfit import tabrepo as tr

MS, M0, REPLICAS, UMBRAL = (50, 100, 200), 100, 400, 0.10


def analiza(X, fam, semilla):
    """Parte las filas en dos mitades: A sirve para predecir, B para observar."""
    rng = np.random.default_rng(semilla)
    o = rng.permutation(X.shape[1])
    A, B = X[:, o[: len(o) // 2]], X[:, o[len(o) // 2:]]
    w = cv.pesos_por_familia(fam)
    baraja = rng.permutation(fam)
    LB = cv.bloques(B, fam)[0]
    LA, _, s2, idx = cv.bloques(A, fam)
    out = {"familias": {f: {"riesgo": float(LA[idx == k].mean()), "mejor": float(np.quantile(LA[idx == k], 0.01)), "ruido": float(np.sqrt(s2[k]))}
                        for k, f in enumerate(np.unique(fam))}}
    for m in MS:
        c = cv.curva_observada(B, w, m, rng, REPLICAS)
        r = {"observado": cv.resumen(c, LB, w), "curva": c.tolist(),
             "techo": cv.resumen(cv.curva_observada(A, w, m, rng, REPLICAS), LA, w)["ot"],
             "ruido_senal": cv.ruido_senal(A, fam, w, m)}
        for modo in ("completo", "ruido", "homogeneo"):
            r[modo] = cv.resumen(*cv.curva_por_familias(A, fam, w, m, rng, REPLICAS, modo), w)["ot"]
        r["barajado"] = cv.resumen(*cv.curva_por_familias(A, baraja, w, m, rng, REPLICAS), w)["ot"]
        out[str(m)] = r
    return out


def conjunto(d):
    P, y, fam, _, tipo = tr.carga(Path(os.environ["TABREPO"]), d)
    out = {"tipo": tipo, "filas": len(y), "configuraciones": len(fam)}
    for cual in ("principal", "error"):
        if cual == "principal" or tipo != "regresion":
            out[cual] = analiza(tr.perdidas(P, y, tipo, cual), fam, tr.semilla(d, "e1-" + cual))
    return d, out


def parcial(x, y, z):
    rx, ry, rz = (rankdata(v) - (len(v) + 1) / 2 for v in (x, y, z))
    quita = lambda a: a - rz * (a @ rz) / (rz @ rz)
    a, b = quita(rx), quita(ry)
    return float(a @ b / np.sqrt((a @ a) * (b @ b) + 1e-300))


def con_intervalo(f, *v, B=4000):
    rng = np.random.default_rng(0)
    n = len(v[0])
    with np.errstate(all="ignore"):
        b = [f(*(x[i] for x in v)) for i in rng.integers(0, n, (B, n))]
    return {"valor": float(f(*v)), "ic95": [float(q) for q in np.nanquantile(b, [0.025, 0.975])]}


def dictamen(R, cual="principal", m=M0):
    ds = [d for d in R if cual in R[d]]
    col = lambda k: np.array([R[d][cual][str(m)][k] for d in ds])
    obs = np.array([R[d][cual][str(m)]["observado"]["ot"] for d in ds])
    sch = np.array([R[d][cual][str(m)]["observado"]["ot_schneider"] for d in ds])
    sp = lambda x, y: float(spearmanr(x, y)[0])
    s = {"conjuntos": len(ds), "material": int(np.sum(obs >= UMBRAL)), "prevalencia": float(np.mean(obs >= UMBRAL)),
         "prevalencia_schneider": float(np.mean(sch >= UMBRAL)), "ot_mediana": float(np.median(obs)), "ot_max": float(obs.max()),
         "homogeneo_max": float(col("homogeneo").max())}
    for k in ("completo", "ruido", "barajado", "techo", "ruido_senal"):
        s["spearman_" + k] = con_intervalo(sp, col(k), obs)
    s["parcial"] = con_intervalo(parcial, col("completo"), obs, col("ruido_senal"))
    s["C1"] = bool(s["prevalencia"] >= 0.10)
    s["C2"] = bool(s["spearman_completo"]["valor"] >= 0.4 and s["spearman_completo"]["ic95"][0] > 0)
    s["C3"] = bool(s["parcial"]["ic95"][0] > 0)
    s["E1"] = s["C1"] and s["C2"] and s["C3"]
    return s


if __name__ == "__main__":
    G = json.loads((RAIZ / "results/e1_conjuntos.json").read_text())["desarrollo"]
    with ProcessPoolExecutor(4) as ex:
        R = dict(ex.map(conjunto, G))
    out = {"dictamen": dictamen(R), "secundarios": {f"principal_m{m}": dictamen(R, m=m) for m in MS if m != M0}
           | {"error_m100": dictamen(R, "error")}, "T": cv.T_REJILLA.tolist(), "conjuntos": R}
    (RAIZ / "results/e1_fuego.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["dictamen"], indent=1))
