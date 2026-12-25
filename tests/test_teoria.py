"""Comprobaciones numéricas de los enunciados del manuscrito, escritas en la segunda revisión sin mirar el código de la fase 2."""
import numpy as np

rng = np.random.default_rng(20261225)


def test_teorema_curva():
    for _ in range(300):
        n, T = int(rng.integers(2, 8)), int(rng.integers(1, 6))
        p, h = rng.dirichlet(np.ones(n)), rng.normal(size=n)
        S = np.append(np.cumsum(p[::-1])[::-1], 0.0)
        formula = h[0] + sum((h[k + 1] - h[k]) * S[k + 1] ** T for k in range(n - 1))
        tiradas = np.stack(np.meshgrid(*[np.arange(n)] * T, indexing="ij"), -1).reshape(-1, T)  # todas las búsquedas posibles
        assert abs(formula - np.sum(p[tiradas].prod(1) * h[tiradas.min(1)])) < 1e-10


def test_regla_de_k():
    for _ in range(2000):
        T, B, d = int(rng.integers(2, 60)), rng.uniform(0, 1), rng.exponential()
        e = np.sort(rng.normal(size=T))[::-1]
        k = np.arange(1, T + 1)
        rho = -B * np.cumsum(e) / k - (1 - 1 / k) * d
        D = np.cumsum(k[:-1] * (e[:-1] - e[1:]))
        assert np.allclose(np.diff(rho), (B * D - d) / (k[:-1] * k[1:]))
        q = np.flatnonzero(B * D >= d)
        assert rho[(q[0] + 1 if len(q) else T) - 1] <= rho.min() + 1e-12


def test_corolario_exponencial_con_T_finito():
    for _ in range(500):
        T, B, beta, d = int(rng.integers(2, 80)), rng.uniform(0.05, 1), rng.exponential(), rng.exponential()
        e = np.append(np.cumsum((beta / np.arange(1, T))[::-1])[::-1], 0.0)
        k = np.arange(1, T + 1)
        rho = -B * np.cumsum(e) / k - (1 - 1 / k) * d
        assert rho[min(T, int(d / (B * beta)) + 1) - 1] <= rho.min() + 1e-10


def test_dividendo_logaritmico():
    for _ in range(3000):
        n = int(rng.integers(2, 12))
        w, l = rng.dirichlet(np.ones(n)), rng.exponential(rng.choice([0.1, 1, 5]), n)
        m = w @ l
        V, M = w @ (l - m) ** 2, (l - m).max()
        assert -np.log(w @ np.exp(-l)) <= m - np.log1p(V / (2 * (1 + M))) + 1e-12


def test_rescate_con_su_constante():
    for _ in range(3000):
        n, m = int(rng.integers(2, 30)), int(rng.integers(10, 2000))
        a = rng.exponential(1, n)
        b = np.maximum(a + rng.normal(0, rng.choice([0.05, 0.5, 2]), n), 0)
        if b.mean() < a.mean():
            a, b = b, a
        d = a - b
        v, M = d.var(), np.abs(d).max() / 2
        kappa = 1 / (8 * (1 + M) + 4 * M**2)
        mezcla = -np.log((np.exp(-a) + np.exp(-b)) / 2).mean()
        assert mezcla <= (a.mean() + b.mean()) / 2 - kappa * v + 1e-12
        if b.mean() - a.mean() <= 2 * kappa * np.sqrt(m * v) * np.sqrt(v / m):
            assert mezcla <= a.mean() + 1e-12


def test_ejemplo_de_unimodalidad():
    f = lambda n: 0.5**n + 0.99**n - 0.9**n
    x = np.array([f(n) for n in range(1, 2000)])
    assert np.sum(np.diff(np.sign(np.diff(x))) != 0) == 2
    q = np.random.default_rng(1).random((200000, 25)).max(1)
    assert abs(np.mean((q <= 0.5) | ((q > 0.9) & (q <= 0.99))) - f(25)) < 0.005
