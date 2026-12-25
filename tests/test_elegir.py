"""Reglas de selección y estadística de la Fase 4 con datos simulados."""
import sys
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(R / "src"), str(R / "experiments")]
import f1_busqueda as bo
import f4_confirmatorio as f4
from automloverfit import elegir as el


def datos(rng, C=60, m=150):
    q = 1 / (1 + np.exp(-1 - rng.normal(size=(C, 1)) * 0.5 - rng.normal(size=(C, m))))
    return q, el.perdida(q, "binario")


def test_caruana_es_voraz_y_stacking_es_mejor_en_validacion():
    q, x = datos(np.random.default_rng(0))
    c = el.caruana(q, "binario", 10)
    assert c[0] == np.argmin(x.mean(1))
    directo = [el.perdida((q[c[:1]].sum(0) + q[j]) / 2, "binario").mean() for j in range(len(q))]
    assert c[1] == np.argmin(directo)
    w = el.stacking(q, "binario", 2000)
    assert abs(w.sum() - 1) < 1e-9 and (w >= 0).all()
    assert el.perdida(w @ q, "binario").mean() <= el.perdida(q[el.caruana(q, "binario", 50)].mean(0), "binario").mean() + 1e-4


def test_stacking_regresion():
    rng = np.random.default_rng(1)
    e = rng.normal(size=(5, 400)) * np.array([1, 1, 2, 3, 3])[:, None]
    w = el.stacking(e, "regresion", 5000)
    C = np.linalg.inv(e @ e.T).sum(1)
    assert np.allclose(w, C / C.sum(), atol=0.02)  # con errores casi independientes la solución sin signo es la convexa


def test_reglas_devuelven_indices_validos():
    rng = np.random.default_rng(2)
    q, x = datos(rng)
    g = el.reglas(x, np.repeat(["a", "b", "c"], 20), rng, np.array([1, 5, 20, 60]))
    assert len(g) == 6 and all(0 <= j < 60 for j in g.values())
    assert g["sin_parada"] == np.argmin(x.mean(1))
    o, k = el.cuantas(q, x, np.repeat(["a", "b", "c"], 20), "binario")
    assert o[0] == g["sin_parada"] and 1 <= k <= 60


def test_gp_ei_encuentra_el_minimo_y_no_repite():
    rng = np.random.default_rng(3)
    X = rng.uniform(size=(400, 2)) * 6
    v = 1 + ((X - 3) ** 2).sum(1) / 10
    D2 = ((X[:, None] - X) ** 2).sum(2)
    b = {}
    s = bo.gp_ei(v, D2, np.full(400, 1 / 400), rng, b)
    assert len(set(s)) == bo.T and np.argmin(v) in s[:60] and len(b) == bo.T - bo.INI


def test_signo_y_holm():
    r = f4.signo(np.r_[-np.ones(9), 1.0])
    assert r["gana"] == 9 and abs(r["p_signo"] - 11 / 1024) < 1e-12
    h = f4.holm({"a": 0.01, "b": 0.04, "c": 0.03})
    assert np.allclose([h["a"], h["b"], h["c"]], [0.03, 0.06, 0.06])
