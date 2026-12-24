"""Lectura de las predicciones por fila de TabRepo (2023_11_14, pliegue exterior 0, predicciones fuera de pliegue)."""
import csv
import hashlib
import io
import json
import zipfile

import numpy as np

EPS = float(np.finfo(np.float32).eps)
FAMILIAS_FUERA = ("FTTransformer", "TabPFN")


def semilla(nombre, uso):
    return int(hashlib.sha256(f"{uso}/{nombre}".encode()).hexdigest()[:12], 16)


def _etiquetas(ruta):
    with zipfile.ZipFile(ruta) as z:
        filas = list(csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf8")))
    return np.array([f[-1] for f in filas[1:]], float)


def carga(carpeta, conjunto, parte="val", max_filas=8000):
    """Devuelve (predicciones (configuraciones, filas[, clases]), etiquetas, familias, nombres, tipo)."""
    d = carpeta / conjunto / "0"
    m = json.loads((d / "metadata.json").read_text())
    forma = tuple(m[f"pred_{parte}_shape"])
    y = _etiquetas(d / f"label-{parte}.csv.zip")
    assert len(y) == forma[1]
    P = np.memmap(d / f"pred-{parte}.dat", dtype=m["dtype"], mode="r", shape=forma)
    fam = np.array([x.split("_")[0] for x in m["models"]])
    ok = ~np.isin(fam, FAMILIAS_FUERA)
    filas = np.arange(forma[1])
    if len(filas) > max_filas:
        filas = np.sort(np.random.default_rng(semilla(conjunto, "filas-" + parte)).choice(len(filas), max_filas, replace=False))
    P = np.asarray(P[:, filas] if len(filas) < forma[1] else P)[ok].astype(np.float64)
    y = y[filas]
    if P.ndim == 3:
        tipo = "multiclase"
    else:
        tipo = "binario" if set(np.unique(y)) <= {0.0, 1.0} else "regresion"
    return P, y, fam[ok], np.array(m["models"])[ok], tipo


def perdidas(P, y, tipo, cual="principal"):
    """Pérdida por fila. principal: logarítmica en clasificación, cuadrática / var(y) en regresión. error: 0-1."""
    if tipo == "regresion":
        return (P - y) ** 2 / y.var()
    if tipo == "binario":
        if cual == "error":
            return ((P > 0.5) != (y > 0.5)).astype(float)
        p = np.clip(np.where(y > 0.5, P, 1 - P), EPS, 1)
    else:
        if cual == "error":
            return (P.argmax(2) != y).astype(float)
        Q = np.clip(P, EPS, 1)
        p = np.take_along_axis(Q, y.astype(int)[None, :, None], 2)[:, :, 0] / Q.sum(2)
    return -np.log(p)
