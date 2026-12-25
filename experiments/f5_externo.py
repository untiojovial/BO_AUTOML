"""Auditoría: ¿coinciden las pérdidas que calculamos con las tablas de error publicadas por separado (Syne Tune, a partir de TabRepo)?

Test exterior, pliegue 0, conjuntos reservados. En binario se compara 1 - AUC; en multiclase, la pérdida logarítmica; en regresión, la raíz del
error cuadrático medio. Las tablas no traen nombres: se compara la lista ordenada de errores de cada familia.
    TABREPO=carpeta python experiments/f5_externo.py     # escribe results/f5_externo.json
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy.stats import rankdata

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))
from automloverfit import tabrepo as tr
from f1_hiperparametros import FAM

D = Path(os.environ.get("TABREPO", "."))


def error(P, y, tipo):
    if tipo == "regresion":
        return np.sqrt(((P - y) ** 2).mean(1))
    if tipo == "binario":
        r = rankdata(P, axis=1)
        a = y > 0.5
        return 1 - (r[:, a].sum(1) - a.sum() * (a.sum() + 1) / 2) / (a.sum() * (~a).sum())
    return tr.perdidas(P, y, tipo).mean(1)


def conjunto(d):
    P, y, fam, nom, tipo = tr.carga(D, d, "test")
    e, out = error(P, y, tipo), {}
    for f in FAM:
        c = D / "syne" / f
        t = json.loads((c / "metadata.json").read_text())["task_names"]
        t = t if isinstance(t, list) else json.loads(t.replace("'", '"'))
        q = (fam == f) & np.array([x.startswith(f + "_r") for x in nom])
        if d in t and q.any():
            a = np.sort(np.asarray(np.load(c / "objectives_evaluations.npy", mmap_mode="r")[t.index(d), :, 0, 0, 0], float))
            b = np.sort(e[q])
            if len(a) == len(b) and np.isfinite(a).all():
                out[f] = float(np.median(np.abs(b - a) / np.maximum(np.abs(a), 1e-9)))
            else:
                out[f] = None
    return d, {"tipo": tipo, "familias": out}


if __name__ == "__main__":
    ds = list(json.loads((RAIZ / "results/f4_confirmacion.json").read_text())["conjuntos"])
    with ProcessPoolExecutor(4) as ex:
        R = dict(ex.map(conjunto, ds))
    S = {}
    for t in ("binario", "multiclase", "regresion"):
        x = [v for r in R.values() if r["tipo"] == t for v in r["familias"].values() if v is not None]
        S[t] = {"pares": len(x), "coinciden": int(np.sum(np.array(x) < 1e-3)), "error_relativo_mediano": float(np.median(x)), "peor": float(np.max(x))}
    S["pares"], S["coinciden"] = sum(S[t]["pares"] for t in list(S)), sum(S[t]["coinciden"] for t in ("binario", "multiclase", "regresion"))
    print(json.dumps(S, indent=1))
    print([(d, f, round(v, 4)) for d, r in R.items() for f, v in r["familias"].items() if v is not None and v >= 1e-3][:40], "\nsin comparar:", sum(v is None for r in R.values() for v in r["familias"].values()))
    (RAIZ / "results/f5_externo.json").write_text(json.dumps({"resumen": S, "conjuntos": R}, indent=1) + "\n")
