"""Secundario de la Fase 4: repite el análisis E1, sin cambios, con los conjuntos reservados.

    TABREPO=carpeta python experiments/f4_replica_e1.py     # escribe results/f4_replica_e1.json
"""
import json
import os
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import e1_fuego as e1
import f4_confirmatorio as f4
from automloverfit import tabrepo as tr


def uno(d):
    if f4.truncado(tr.carga(Path(os.environ["TABREPO"]), d)[0]) > 0.02:
        return d, None
    return e1.conjunto(d)


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    G = json.loads((e1.RAIZ / "results/e1_conjuntos.json").read_text())["confirmacion"]
    with ProcessPoolExecutor(4) as ex:
        R = {d: r for d, r in ex.map(uno, G) if r}
    out = {"dictamen": e1.dictamen(R), "ot": {d: r["principal"]["100"]["observado"]["ot"] for d, r in R.items()}}
    (e1.RAIZ / "results/f4_replica_e1.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["dictamen"], indent=1))
