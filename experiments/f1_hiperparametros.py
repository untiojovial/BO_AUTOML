"""Recupera los hiperparámetros de cada configuración de TabRepo a partir de las tablas de Syne Tune, que no traen nombres.

La fila de cada configuración se identifica casando su pérdida logarítmica de validación en tres conjuntos multiclase de DESARROLLO.
    TABREPO=carpeta python experiments/f1_hiperparametros.py    # escribe TABREPO/hiperparametros.json (no va al repositorio)
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

from e1_conjuntos import abre

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from automloverfit import tabrepo as tr

URL = "https://huggingface.co/datasets/synetune/blackbox-repository/resolve/eebe421f27dba59c7d90c4a8f4549a9c7911cf40/tabrepo_"
FAM = ("CatBoost", "ExtraTrees", "KNeighbors", "LightGBM", "LinearModel", "NeuralNetTorch", "RandomForest", "XGBoost")
EPS = (float(np.finfo(np.float32).eps), 1e-7, 1e-10, 1e-15, float(np.finfo(np.float64).eps))
CLAVE = ("page-blocks", "waveform-5000", "steel-plates-fault")

if __name__ == "__main__":
    D = Path(os.environ["TABREPO"])
    L = {}
    for d in CLAVE:
        P, y, _, n, t = tr.carga(D, d)
        assert t == "multiclase"
        p = np.take_along_axis(P, y.astype(int)[None, :, None], 2)[:, :, 0]
        # la tabla de Syne Tune se calculó con otro recorte de las probabilidades nulas: se prueban varios
        for eps in EPS:
            L[eps, d] = dict(zip(n, -np.log(np.clip(p, eps, 1)).mean(1)))
    out = {}
    for f in FAM:
        c = D / "syne" / f
        c.mkdir(parents=True, exist_ok=True)
        for a in ("hyperparameters.parquet", "objectives_evaluations.npy", "metadata.json"):
            if not (c / a).exists():
                b = abre(f"{URL}{f}/{a}").read()
                (c / a).write_bytes(b)
        H = pd.read_parquet(c / "hyperparameters.parquet")
        meta = json.loads((c / "metadata.json").read_text())
        tareas = meta["task_names"]
        tareas = tareas if isinstance(tareas, list) else json.loads(tareas.replace("'", '"'))
        O = np.load(c / "objectives_evaluations.npy", mmap_mode="r")
        nombres = [x for x in L[EPS[0], CLAVE[0]] if x.startswith(f + "_r") and all(x in L[EPS[0], d] for d in CLAVE)]
        Z = np.stack([np.asarray(O[tareas.index(d), :, 0, 0, 1], float) for d in CLAVE], 1)  # 1 = error de validación
        mejor = None
        for eps in EPS:
            Y = np.array([[L[eps, d][x] for d in CLAVE] for x in nombres])
            dist = np.abs(Z[:, None] / Y[None] - 1).max(2)
            i, j = linear_sum_assignment(np.log(dist + 1e-9))
            e = dist[i, j]
            if mejor is None or np.median(e) < np.median(mejor[2]):
                mejor = i, j, e, eps
        i, j, e, eps = mejor
        print(f"{f:15s} filas {len(H)} casadas {np.sum(e < 1e-3)} recorte {eps:.1e} error mediano {np.median(e):.1e} peor {e.max():.1e}")
        for a, b in zip(i[e < 1e-3], j[e < 1e-3]):
            out[nombres[b]] = {k: (v.item() if hasattr(v, "item") else v) for k, v in H.iloc[a].items()}
    (D / "hiperparametros.json").write_text(json.dumps(out))
    print(len(out), "configuraciones con hiperparámetros")
