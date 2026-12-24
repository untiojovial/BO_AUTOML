"""Ensayo general del análisis E1 con archivos simulados: ninguna predicción real."""
import csv
import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(R / "src"), str(R / "experiments")]
import e1_fuego as e1


def escribe(d, tipo, rng, heterogeneo, n=1000, C=40):
    d.mkdir(parents=True)
    fam = ["A", "B", "TabPFN"]
    modelos = [f"{f}_r{i}_BAG_L1" for f in fam for i in range(C)]
    y = rng.integers(0, 3 if tipo == "multiclase" else 2, n).astype(float) if tipo != "regresion" else rng.normal(size=n)
    esc = np.repeat([0.8, 3.0 if heterogeneo else 0.8, 1.0], C)[:, None]
    if tipo == "regresion":
        P = y + 0.5 * rng.normal(size=(3 * C, n)) * esc
    elif tipo == "binario":
        P = 1 / (1 + np.exp(-(2 * y - 1) * 1.0 - esc * rng.normal(size=(3 * C, n))))
    else:
        P = np.exp(1.5 * np.eye(3)[y.astype(int)] + esc[:, :, None] * rng.normal(size=(3 * C, n, 3)))
        P /= P.sum(2, keepdims=True)
    P.astype("float32").tofile(d / "pred-val.dat")
    json.dump({"models": modelos, "pred_val_shape": P.shape, "dtype": "float32"}, open(d / "metadata.json", "w"))
    s = io.StringIO()
    csv.writer(s).writerows([["", "y"]] + [[i, v] for i, v in enumerate(y)])
    with zipfile.ZipFile(d / "label-val.csv.zip", "w") as z:
        z.writestr("label-val.csv", s.getvalue())


def test_ensayo_general(tmp_path, monkeypatch):
    monkeypatch.setenv("TABREPO", str(tmp_path))
    monkeypatch.setattr(e1, "REPLICAS", 50)
    rng, out = np.random.default_rng(0), {}
    for i in range(9):
        tipo = ("binario", "multiclase", "regresion")[i % 3]
        escribe(tmp_path / f"d{i}" / "0", tipo, rng, i % 2 == 0)
        d, r = e1.conjunto(f"d{i}")
        assert r["tipo"] == tipo and r["configuraciones"] == 80 and ("error" in r) == (tipo != "regresion")
        out[d] = r
    s = e1.dictamen(out)
    assert s["conjuntos"] == 9 and np.isfinite(s["spearman_completo"]["valor"])


def test_parcial_y_criterios():
    rng = np.random.default_rng(0)
    z, u = rng.normal(size=(2, 400))
    assert abs(e1.parcial(z + 0.1 * u, z - 0.1 * u, z)) > 0.5
    assert abs(e1.parcial(z + rng.normal(size=400), z + rng.normal(size=400), z)) < 0.15
