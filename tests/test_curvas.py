import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from automloverfit import curvas as cv


def sintetico(rng, sB, n=1200, C=300, rhoA=0.0, peor=0.03):
    """Dos familias: A buena con ruido 1; B peor en `peor`, con ruido sB."""
    fam = np.repeat(["A", "B"], C)
    L = np.r_[0.20 + 0.005 * rng.standard_normal(C), 0.20 + peor + 0.005 * rng.standard_normal(C)]
    e = np.r_[np.sqrt(1 - rhoA) * rng.standard_normal((C, n)) + np.sqrt(rhoA) * rng.standard_normal(n), sB * rng.standard_normal((C, n))]
    return L[:, None] + 0.3 * e, fam


def test_curva_coincide_con_simulacion():
    rng = np.random.default_rng(0)
    p, r, w = rng.normal(size=30), rng.normal(size=30), rng.dirichlet(np.ones(30))
    c = cv.curva(p, r, w, T=np.array([1, 2, 7]))
    for j, t in enumerate((1, 2, 7)):
        g = rng.choice(30, size=(400000, t), p=w)
        x = r[g[np.arange(len(g)), p[g].argmin(1)]]
        assert abs(x.mean() - c[j]) < 5 * x.std() / 632
    assert abs(c[0] - w @ r) < 1e-12


def test_homogeneo_no_empeora():
    rng = np.random.default_rng(1)
    X, fam = sintetico(rng, 3.0)
    w = cv.pesos_por_familia(fam)
    c, _ = cv.curva_por_familias(X, fam, w, 100, rng, modo="homogeneo", replicas=2000)
    assert c[-1] - c.min() < 1e-4


def test_curva_observada_y_predicha_son_insesgadas():
    for sB, peor in ((3.0, 0.03), (3.0, 0.1)):
        obs, pre, real = [], [], []
        for semilla in range(8):
            rng = np.random.default_rng(100 + semilla)
            X, fam = sintetico(rng, sB, peor=peor)
            w = cv.pesos_por_familia(fam)
            A, B = X[:, :600], X[:, 600:]
            r2 = np.random.default_rng(100 + semilla)
            L = np.r_[0.20 + 0.005 * r2.standard_normal(300), 0.20 + peor + 0.005 * r2.standard_normal(300)]
            sd = np.repeat([0.03, 0.03 * sB], 300)[:, None]
            real.append(cv.resumen(cv.curva(L[:, None] + sd * rng.standard_normal((600, 400)), L, w).mean(1), L, w)["perdido"])
            obs.append(cv.resumen(cv.curva_observada(B, w, 100, rng, 200), cv.bloques(B, fam)[0], w)["perdido"])
            pre.append(cv.resumen(*cv.curva_por_familias(A, fam, w, 100, rng, 200), w)["perdido"])
        assert np.mean(real) > 0.01
        for x in (obs, pre):
            assert abs(np.mean(x) / np.mean(real) - 1) < 0.25


def test_correlacion_distinta_tambien_empeora():
    rng = np.random.default_rng(3)
    X, fam = sintetico(rng, 1.0, rhoA=0.99)
    w = cv.pesos_por_familia(fam)
    c, L = cv.curva_por_familias(X, fam, w, 100, rng, replicas=2000)
    assert cv.resumen(c, L, w)["ot"] > 0.05
