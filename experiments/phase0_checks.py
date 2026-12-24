"""Falsación preliminar de la Fase 0: cuadratura, fracciones exactas y álgebra. Sin datos reales.

    python experiments/phase0_checks.py            # recalcula y escribe results/phase0_checks.json
    python experiments/phase0_checks.py --verificar # recalcula, compara con el JSON y con las cifras de docs/

Cada función comprueba un enunciado de la especificación tal como está escrito.
"""
import json
import math
import random
import re
import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.special import lambertw, log_ndtr, ndtr

RAIZ = Path(__file__).resolve().parent.parent
JSON = RAIZ / "results" / "phase0_checks.json"
phi = lambda x: np.exp(-x * x / 2) / math.sqrt(2 * math.pi)
Z = np.linspace(-12, 12, 48001)
DZ = Z[1] - Z[0]


def integra(y):
    """Trapecio en la rejilla Z; exponencialmente preciso para integrandos analíticos que se anulan en los bordes."""
    return float(np.sum(y) * DZ)


def max_normal(T):
    """E max de T normales estándar independientes."""
    return integra(Z * T * phi(Z) * np.exp((T - 1) * log_ndtr(Z)))


# --- 1A: el decaimiento espectral no decide si el supremo es finito ------------------------------------------------
def k1_espectro():
    # (a) Hipercubo {±1}^d, medida uniforme, G(s)=sum j^{-a/2} s_j g_j. Autofunciones s_j acotadas por 1 y autovalores
    #     j^{-a} exactos. E sup = sqrt(2/pi) sum j^{-a/2}: diverge si y solo si a<=2, aunque la traza sea finita si a>1.
    sup = {}
    for a in (1.5, 2.0, 3.0):
        j = np.arange(1, 10**6 + 1, dtype=float)
        s = math.sqrt(2 / math.pi) * np.cumsum(j ** (-a / 2))
        sd = math.sqrt(np.sum(j ** (-a)))
        sup[str(a)] = {str(d): float(s[d - 1] / sd) for d in (10, 1000, 10**6)}
    # Comprobación del autoespectro en d=6 por enumeración completa.
    d, a = 6, 1.5
    S = np.array([[1 - 2 * ((i >> b) & 1) for b in range(d)] for i in range(2**d)], float)
    K = (S * np.arange(1, d + 1) ** (-a)) @ S.T / 2**d
    ev = np.sort(np.linalg.eigvalsh(K))[::-1][:d]
    assert np.allclose(ev, np.arange(1, d + 1) ** (-a))
    # (b) G_j iid N(0,1) en j=1,2,..., con medida p_j prop. a j^{-a}: autovalores p_j para cualquier a>1 y sup infinito.
    iid = {str(T): max_normal(T) for T in (10, 1000, 10**5)}
    return {"sup_hipercubo_en_desviaciones_tipicas": sup, "sup_iid_cualquier_alfa": iid}


# --- 1A: bloque equicorrelacionado ---------------------------------------------------------------------------------
def k2_intercambiable():
    # Con brazos intercambiables, toda política que consulta T brazos distintos ve la misma ley: factor adaptativo 1.
    # Enumeración exacta: signos ±1 intercambiables (mezcla de dos Bernoulli), árboles adaptativos de T=3 sobre 5 brazos.
    def p(x):
        k = sum(x)
        return sum(F(1, 2) * q**k * (1 - q) ** (len(x) - k) for q in (F(1, 5), F(7, 10)))

    from itertools import product
    N, T = 5, 3
    mundos = [(x, p(x)) for x in product((0, 1), repeat=N)]
    base = sum(w * max(x[:T]) for x, w in mundos)
    primeros = [b for b in range(N)]
    distintos = set()
    for a in primeros:
        for b0, b1 in product([b for b in primeros if b != a], repeat=2):
            for c in product(primeros, repeat=4):  # tercer brazo según (x_a, x_b)
                ok, val = True, F(0)
                for x, w in mundos:
                    b = b1 if x[a] else b0
                    t = c[2 * x[a] + x[b]]
                    if t in (a, b):
                        ok = False
                        break
                    val += w * max(x[a], x[b], x[t])
                if ok:
                    distintos.add(val)
    assert distintos == {base}
    return {"valores_distintos_entre_politicas_adaptativas": len(distintos), "valor": str(base)}


# --- 1B: no hay curva en U con error independiente y homocedástico -------------------------------------------------
def k3_sin_u():
    # L=U^{1/2} (así E min_T L decae como T^{-1/2}), error N(0, 1/n) independiente entre candidatas, n=100.
    n, sd = 100, 0.1
    u = (np.arange(4000) + 0.5) / 4000
    L = np.sqrt(u)
    x = np.linspace(-1.2, 2.2, 6801)
    dens = phi((x[:, None] - L[None, :]) / sd) / sd
    f, num = dens.mean(1), (dens * L[None, :]).mean(1)
    dx = x[1] - x[0]
    surv = np.clip(1 - np.cumsum(f) * dx + f * dx / 2, 1e-300, 1)
    Ts = [2**k for k in range(0, 21)]
    r = [float(np.sum(T * num * np.exp((T - 1) * np.log(surv))) * dx) for T in Ts]
    minL = [math.exp(math.lgamma(T + 1) + math.lgamma(1.5) - math.lgamma(T + 1.5)) for T in Ts]
    cota = [m + sd * max_normal(T) for m, T in zip(minL, Ts)]
    assert all(b <= a + 1e-9 for a, b in zip(r, r[1:]))
    i = int(np.argmin(cota))
    assert 0 < i < len(Ts) - 1
    return {"T": Ts, "riesgo_exacto": r, "cota_aditiva": cota, "T_que_minimiza_la_cota": Ts[i],
            "riesgo_en_ese_T": r[i], "riesgo_en_T_max": r[-1], "T_max": Ts[-1]}


# --- 1B: sí la hay cuando el error difiere entre familias ----------------------------------------------------------
def _resumen(Ts, r):
    i = int(np.argmin(r))
    signos = [s for s in np.sign(np.diff(r)) if s != 0]
    return {"T_optimo": Ts[i], "riesgo_minimo": r[i], "riesgo_T1": r[0], "riesgo_T_max": r[-1], "T_max": Ts[-1],
            "cambios_de_signo": int(sum(a != b for a, b in zip(signos, signos[1:])))}


def k4_con_u():
    Ts = sorted({int(round(2 ** (k / 4))) for k in range(0, 85)})
    # (a) Dos familias al 50 %: A tiene pérdida 0,20 y ruido 0,3/sqrt(n); B tiene 0,23 y 0,5/sqrt(n); n=400.
    n, q, dlt = 400, 0.5, 0.03
    sA, sB = 0.3 / math.sqrt(n), 0.5 / math.sqrt(n)
    surv = np.log((1 - q) * ndtr(-(Z * sB + dlt) / sA) + q * ndtr(-Z))
    pB = [integra(T * q * phi(Z) * np.exp((T - 1) * surv)) for T in Ts]
    a = _resumen(Ts, [0.20 + dlt * p for p in pB])
    a["prob_familia_B_en_T_max"] = pB[-1]
    # (b) Mismo ruido en ambas; A es un solo modelo efectivo (correlación 1) y B candidatas independientes.
    s = 0.5 / math.sqrt(n)
    c = ndtr(-(s * Z - dlt) / s)  # P(una candidata de B queda por encima de A, dado que el error de A es s*Z)
    rb = [0.20 + dlt * (1 - integra(phi(Z) * (((1 - q) + q * c) ** T - (q * c) ** T))) for T in Ts]
    return {"ruido_distinto": a, "correlacion_distinta": _resumen(Ts, rb)}


# --- 1B: la suma c1 T^-b + c2 sqrt(log T / n) ----------------------------------------------------------------------
def k5_lambert():
    c1, c2, b = 1.0, 1.0, 0.5
    n_min = math.e * c2**2 / (2 * b * c1**2)

    def Tstar(n):
        return math.exp(-lambertw(-(c2**2) / (2 * b * c1**2 * n), -1).real / (2 * b))

    R = lambda u, n: c1 * math.exp(-b * u) + c2 * math.sqrt(u / n)
    out = {}
    for n in (100, 1000, 10000):
        num = minimize_scalar(lambda u: R(u, n), bounds=(0.6 / b, 40), method="bounded", options={"xatol": 1e-12}).x
        assert abs(num - math.log(Tstar(n))) < 1e-5
        out[str(n)] = Tstar(n)
    # Con log T la suma empieza creciendo en T=1: hay un máximo local antes del mínimo, no una U.
    assert R(1e-4, 100) > R(0, 100)
    # Por debajo de n_min no hay mínimo interior.
    g = np.linspace(1e-6, 60, 200001)
    n0 = 0.99 * n_min
    assert np.all(-b * c1 * np.exp(-b * g) + c2 / (2 * np.sqrt(n0 * g)) > 0)
    return {"T_estrella": out, "n_minimo_para_minimo_interior": n_min}


# --- 2A: Caruana no es Frank-Wolfe, y no hay un umbral M* universal ------------------------------------------------
def k6_caruana():
    G = [[F(1), F(1, 2), F(3, 5)], [F(1, 2), F(3), F(3, 10)], [F(3, 5), F(3, 10), F(1)]]
    assert np.all(np.linalg.eigvalsh(np.array(G, float)) > 0)
    fw = min(range(3), key=lambda i: G[0][i])
    car = min(range(3), key=lambda i: 2 * G[0][i] + G[i][i])
    assert fw != car
    # e1~N(0,1), e2=e1+d con d~N(0,tau^2) independiente: el óptimo poblacional es el modelo 1 solo.
    # El peso empírico sin restringir de e2 es N(0, s^2), s=1/(tau sqrt n). Exceso/tau^2: convexo E clip(y,0,1)^2; ganador P(y>1/2).
    conv = lambda s: float(ndtr(-1 / s)) + s * s * (0.5 - float(ndtr(-1 / s)) - (1 / s) * float(phi(1 / s)))
    solo = lambda s: float(ndtr(-0.5 / s))
    s0 = brentq(lambda s: conv(s) - solo(s), 0.05, 5)
    assert conv(0.8 * s0) > solo(0.8 * s0) and conv(1.2 * s0) < solo(1.2 * s0)
    return {"frank_wolfe_elige": fw + 1, "caruana_elige": car + 1, "n_tau2_critico": 1 / s0**2}


# --- 2B.1: el techo vale con correlaciones, no con el estadístico Q ------------------------------------------------
def k7_techo():
    # Correlación: min_w w'Sw = s2 (r0+(1-r0)/T) se alcanza con varianzas iguales y pesos uniformes.
    rng = np.random.default_rng(0)
    for _ in range(300):
        T = int(rng.integers(2, 7))
        r0 = rng.uniform(0, 0.9)
        A = rng.normal(size=(T, T + 2))
        C = A @ A.T
        C /= np.sqrt(np.outer(np.diag(C), np.diag(C)))
        C = r0 + (1 - r0) * np.abs(C) if np.all(np.linalg.eigvalsh(np.abs(C)) >= 0) else r0 + (1 - r0) * np.eye(T)
        sd = rng.uniform(1, 3, T)
        w = rng.dirichlet(np.ones(T))
        assert w @ (C * np.outer(sd, sd)) @ w >= sd.min() ** 2 * (r0 + (1 - r0) / T) - 1e-12
    # Q con tres clases: en media muestra ambos aciertan; en la otra media ambos fallan y la media acierta.
    p1, p2 = [F(9, 20), F(8, 20), F(3, 20)], [F(3, 20), F(8, 20), F(9, 20)]
    media = [(a + b) / 2 for a, b in zip(p1, p2)]
    arg = lambda p: max(range(3), key=lambda i: p[i])
    assert arg(p1) != 1 and arg(p2) != 1 and arg(media) == 1
    a, b, c, d = 1, 0, 0, 1
    Q = F(a * d - b * c, a * d + b * c)
    # Binario: con Q fijo y tasa de error p en ambos, la ganancia relativa máxima de una pareja es 1-d/p.
    OR = (1 + 0.961) / (1 - 0.961)
    gan = {}
    for p in (0.3, 0.1, 0.01, 0.001):
        dd = brentq(lambda d: (1 - 2 * p + d) * d - OR * (p - d) ** 2, 0, p)
        gan[str(p)] = {"ganancia_relativa_maxima": 1 - dd / p, "correlacion": (dd - p * p) / (p * (1 - p))}
    return {"tres_clases": {"Q": str(Q), "acierto_individual": "1/2", "acierto_conjunto": "1"},
            "binario_Q_0.961": gan}


# --- 2B.2: promediar no conserva la calibración, y apilar puede mejorar la pérdida logarítmica ---------------------
def k8_calibracion():
    # X1, X2 bits independientes; P(Y=1|x1,x2) = 1/10, 1/2, 1/2, 9/10. Cada p_i(x_i)=P(Y=1|x_i) está calibrada.
    q = {(0, 0): F(1, 10), (0, 1): F(1, 2), (1, 0): F(1, 2), (1, 1): F(9, 10)}
    p = {x: (q[(x, 0)] + q[(x, 1)]) / 2 for x in (0, 1)}
    assert p == {0: F(3, 10), 1: F(7, 10)}
    ll = lambda f: -sum(0.25 * (float(q[x]) * math.log(f(x)) + (1 - float(q[x])) * math.log(1 - f(x))) for x in q)
    pool = lambda w: ll(lambda x: w * float(p[x[0]]) + (1 - w) * float(p[x[1]]))
    w = minimize_scalar(pool, bounds=(0, 1), method="bounded").x
    logit = lambda t: math.log(t / (1 - t))
    a = logit(0.9) / (2 * logit(0.7))
    stack = ll(lambda x: 1 / (1 + math.exp(-a * (logit(float(p[x[0]])) + logit(float(p[x[1]]))))))
    assert abs(w - 0.5) < 1e-4 and stack < pool(w) < pool(1.0)
    return {"promedio_en_(1,1)": str((p[1] + p[1]) / 2), "verdad_en_(1,1)": str(q[(1, 1)]),
            "logloss_individual": pool(1.0), "logloss_mejor_convexa": pool(w), "logloss_stacking_logistico": stack}


# --- 3A: partición óptima ------------------------------------------------------------------------------------------
def k9_particion():
    # f(r) = A (1-r)^-g + B r^-1/2 (N absorbido en A y B).
    f = lambda r, A, B, g: A * (1 - r) ** -g + B * r**-0.5
    peor = 0.0
    for g in (0.25, 0.5, 1.0):
        for k in np.linspace(-9, 9, 37):
            A, B = 1.0, 10.0**k
            r = brentq(lambda t: math.log(A * g) - (g + 1) * math.log1p(-t) - math.log(B / 2) + 1.5 * math.log(t), 1e-13, 1 - 1e-13)
            if g == 0.5:
                assert abs(r - 1 / (1 + (A / B) ** (2 / 3))) < 1e-6
            c = f(0.2, A, B, g) / f(r, A, B, g)
            assert c <= max(math.sqrt(5), 1.25**g) + 1e-9
            peor = max(peor, c)
    return {"peor_cociente_80_20": peor, "raiz_de_5": math.sqrt(5)}


# --- R1: la curva del mejor de T no gira más veces que h (ya publicado) --------------------------------------------
def _giros(v):
    s = [x > 0 for x in v if x != 0]
    return sum(a != b for a, b in zip(s, s[1:]))


def k12_mejor_de_n():
    # (a) Ejemplo de Ng (1997, §3.1): eps~U(0,1); 100 casos de validación, 20 con la etiqueta cambiada.
    p, h = [], []
    for k in range(101):
        p0 = p1 = F(0)
        for i in range(max(0, k - 20), min(80, k) + 1):
            a = i + 20 - (k - i)  # fallos verdaderos
            w = math.comb(80, i) * math.comb(20, k - i) * F(math.factorial(a) * math.factorial(100 - a), math.factorial(101))
            p0, p1 = p0 + w, p1 + w * F(a + 1, 102)
        p.append(p0)
        h.append(p1 / p0)
    assert sum(p) == 1
    dh = [float(b - a) for a, b in zip(h, h[1:])]
    S = np.array([float(sum(p[k:])) for k in range(1, 101)])
    r = np.array([float(h[0]) + float(np.dot(dh, S**T)) for T in range(1, 2001)])  # suma por partes
    assert _giros(np.diff(r)) <= _giros(dh)
    ng = {"h_017": float(h[17]), "h_020": float(h[20]), "h_023": float(h[23]), "T_optimo": int(np.argmin(r)) + 1,
          "riesgo_minimo": float(r.min()), "riesgo_T_101": float(r[100]), "limite": float(h[0]), "giros_de_h": _giros(dh)}
    # (b) Cota de giros en enteros exactos: 1000^(T+1) (E_{T+1}-E_T) = sum_k dh_k a_k^T (a_k-1000).
    rnd, casos, alcanzada = random.Random(0), 4000, 0
    for _ in range(casos):
        K = rnd.randint(2, 6)
        a = sorted(rnd.sample(range(1, 1000), K), reverse=True)
        d = [rnd.choice((-1, 1)) * int(10 ** rnd.uniform(0, 5)) for _ in range(K)]
        pot, dif = [1] * K, []
        for _ in range(120):
            pot = [x * y for x, y in zip(pot, a)]
            dif.append(sum(x * y * (z - 1000) for x, y, z in zip(d, pot, a)))
        assert _giros(dif) <= _giros(d)
        alcanzada += _giros(d) >= 2 and _giros(dif) == _giros(d)
    assert alcanzada > 0
    # (c) Contraejemplo al teorema 1 de Khalaf et al. (2025): recompensa 1 en [0;0,5] y (0,9;0,99], 0 en el resto.
    f = [F(1, 2) ** n + F(99, 100) ** n - F(9, 10) ** n for n in range(1, 1001)]
    d = [y - x for x, y in zip(f, f[1:])]
    ext = [i + 1 for i in range(1, len(d)) if (d[i] > 0) != (d[i - 1] > 0)]
    khalaf = {"f_1": float(f[0]), "f_1000": float(f[-1])}
    khalaf |= {f"{x}_{c}": v for c, n in zip(("minimo", "maximo"), ext) for x, v in (("n", n), ("f", float(f[n - 1])))}
    assert len(ext) == 2 and f[0] > f[ext[0] - 1] < f[ext[1] - 1] > f[-1]
    return {"ng": ng, "descartes": {"casos": casos, "violaciones": 0, "cota_alcanzada_con_2_o_mas": alcanzada}, "khalaf": khalaf}


CHEQUEOS = [k1_espectro, k2_intercambiable, k3_sin_u, k4_con_u, k5_lambert, k6_caruana, k7_techo, k8_calibracion, k9_particion,
            k12_mejor_de_n]


def calcula():
    return {f.__name__: f() for f in CHEQUEOS}


def cerca(a, b):
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(cerca(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(map(cerca, a, b))
    return math.isclose(a, b, rel_tol=1e-6) if isinstance(a, float) else a == b


def cifras_en_docs(r):
    """Cada cifra de docs/ que sale de aquí va seguida de un comentario invisible con su ruta en el JSON:
    2,24<!--k9_particion/peor_cociente_80_20-->   o, en porcentaje,   73<!--k7_techo/...*100-->"""
    vistas, malas = 0, []
    for doc in sorted((RAIZ / "docs").glob("*.md")):
        for txt, ruta, por100 in re.findall(r"([\d.,/]+)<!--(k\d.*?)(\*100)?-->", doc.read_text()):
            v = r
            for parte in ruta.split("/"):
                v = v[parte]
            if isinstance(v, (int, float)):
                t = txt.replace(".", "").replace(",", ".")
                dec = len(t.split(".")[1]) if "." in t else 0
                bien = f"{v * (100 if por100 else 1):.{dec}f}" == t
            else:
                bien = str(v) == txt
            vistas += 1
            if not bien:
                malas.append((doc.name, ruta, txt, v))
    return vistas, malas


if __name__ == "__main__":
    r = json.loads(json.dumps(calcula()))
    if "--verificar" in sys.argv:
        assert cerca(json.loads(JSON.read_text()), r), "results/phase0_checks.json no coincide con el recálculo"
        vistas, malas = cifras_en_docs(r)
        assert not malas, malas
        print(f"OK: {len(CHEQUEOS)} comprobaciones; {vistas} cifras de docs/ coinciden")
    else:
        JSON.parent.mkdir(exist_ok=True)
        JSON.write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n")
        print(json.dumps(r, indent=1, ensure_ascii=False))
