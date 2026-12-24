"""Curva exacta T -> riesgo del elegido cuando se extraen T configuraciones al azar de una reserva finita.

Convenio: `perdidas` es una matriz (configuraciones, filas) con la pérdida de cada configuración en cada fila.
"""
import numpy as np

T_REJILLA = np.unique(np.round(np.geomspace(1, 1000, 40)).astype(int))


def pesos_por_familia(familias):
    """Se sortea primero la familia, a partes iguales, y luego la configuración dentro de ella."""
    _, idx, n = np.unique(familias, return_inverse=True, return_counts=True)
    return 1.0 / (len(n) * n[idx])


def curva(puntuacion, riesgo, pesos, T=T_REJILLA):
    """E[riesgo del elegido] tras T extracciones con reemplazo; gana la menor puntuación. Exacta, sin simular el orden.

    P(gana la k-ésima) = S_k^T - S_{k+1}^T, con S_k la masa de las que puntúan igual o peor que ella.
    `puntuacion` puede ser (configuraciones,) o (configuraciones, réplicas); `riesgo`, lo mismo.
    """
    P = puntuacion.reshape(len(pesos), -1)
    R = np.broadcast_to(riesgo.reshape(len(pesos), -1), P.shape)
    o = np.argsort(P, axis=0, kind="stable")
    w, r = pesos[o], np.take_along_axis(R, o, 0)
    S = np.clip(np.cumsum(w[::-1], 0)[::-1], 0, 1)
    S[0] = 1.0
    with np.errstate(divide="ignore"):
        lS = np.log(np.vstack([S, np.zeros((1, P.shape[1]))]))
    out = np.empty((len(T), P.shape[1]))
    for j, t in enumerate(T):
        p = np.exp(t * lS)
        out[j] = np.sum((p[:-1] - p[1:]) * r, 0)
    return out if puntuacion.ndim > 1 else out[:, 0]


def cuantil_ponderado(x, w, q=0.5):
    o = np.argsort(x)
    return float(x[o][np.searchsorted(np.cumsum(w[o]), q * w.sum())])


def margen(riesgo, pesos):
    """Distancia entre la configuración típica (mediana) y las mejores (cuantil 1 %). Escala siempre positiva."""
    return max(cuantil_ponderado(riesgo, pesos) - cuantil_ponderado(riesgo, pesos, 0.01), 1e-12)


def resumen(c, riesgo, pesos):
    """Overtuning de una curva media: lo perdido desde el mejor T, relativo a dos escalas."""
    perdido = float(c[-1] - c.min())
    return {"perdido": perdido,
            "ot": perdido / margen(riesgo, pesos),
            "ot_schneider": perdido / max(float(c[0] - c.min()), 1e-12),      # definición 3.2 de Schneider et al.
            "T_mejor": int(T_REJILLA[int(np.argmin(c))])}


def curva_observada(perdidas, pesos, m, rng, replicas=400):
    """Valida con m filas al azar y mide el riesgo en las restantes; media sobre particiones."""
    C, n = perdidas.shape
    tot = perdidas.sum(1)
    M = np.zeros((n, replicas))
    for b in range(replicas):
        M[rng.choice(n, m, replace=False), b] = 1
    val = perdidas @ M
    return curva(val / m, (tot[:, None] - val) / (n - m), pesos).mean(1)


def bloques(perdidas, familias):
    """Riesgo por configuración, covarianza entre las medias de familia y varianza propia por familia.

    El riesgo se contrae hacia la media de su familia para que su dispersión no incluya el error de estimarlo:
    sin eso, la familia más ruidosa parece tener configuraciones buenas que no existen.
    """
    L = perdidas.mean(1)
    E = perdidas - L[:, None]
    fs, idx = np.unique(familias, return_inverse=True)
    F = np.stack([E[idx == k].mean(0) for k in range(len(fs))])
    s2 = np.array([np.mean((E[idx == k] - F[k]) ** 2) for k in range(len(fs))])
    for k in range(len(fs)):
        x = L[idx == k]
        v = x.var()
        L[idx == k] = x.mean() + np.sqrt(max(0.0, 1 - s2[k] / E.shape[1] / v) if v > 0 else 0.0) * (x - x.mean())
    return L, F @ F.T / E.shape[1], s2, idx


def curva_por_familias(perdidas, familias, pesos, m, rng, replicas=400, modo="completo"):
    """Curva que predice un modelo gaussiano en el que el ruido solo depende de la familia.

    modo: 'completo'; 'ruido' (varianzas propias distintas, sin parte de familia);
          'homogeneo' (la misma varianza para todas y nada común: control, K3 predice que no hay overtuning).
    """
    L, G, s2, idx = bloques(perdidas, familias)
    z = rng.standard_normal((len(L), replicas))
    if modo == "homogeneo":
        ruido = np.sqrt(np.sum(pesos * s2[idx])) * z
    else:
        ruido = np.sqrt(s2[idx])[:, None] * z
        if modo == "completo":
            v, U = np.linalg.eigh(G)
            ruido = ruido + (U * np.sqrt(np.clip(v, 0, None)) @ rng.standard_normal((len(v), replicas)))[idx]
    return curva(L[:, None] + ruido / np.sqrt(m), L, pesos).mean(1), L


def ruido_senal(perdidas, familias, pesos, m):
    """Ruido típico de la validación, sin la parte común a todas, partido por el margen. Ignora las familias."""
    E = perdidas - perdidas.mean(1, keepdims=True)
    E = E - pesos @ E
    return float(np.sqrt(pesos @ np.mean(E**2, 1) / m) / margen(bloques(perdidas, familias)[0], pesos))
