"""Constantes certificadas con aritmética de bolas (Arb): medias de los estadísticos de orden de T normales y k* del teorema 3.

    python experiments/f3_arb.py      # escribe results/arb_certificates.json
"""
import json
from pathlib import Path

from flint import acb, arb, ctx, fmpz

ctx.prec = 400
LIM = 25


def media_orden(T, i):
    """E Z_(i), i-ésima mayor de T normales: integral de Arb en [-LIM, LIM] más cota de las colas i C(T,i) phi(LIM) * 2."""
    c = arb(fmpz(T).bin_uiui(T, i)) * i if hasattr(fmpz, "bin_uiui") else arb(T).bin(i) * i
    r2, rp = arb(2).sqrt(), (2 * arb.pi()).sqrt()

    def f(x, _):
        Q = (x / r2).erfc() / 2  # P(Z > x)
        P = (-x / r2).erfc() / 2
        return x * P ** (T - i) * Q ** (i - 1) * (-x * x / 2).exp() / rp

    s = sum((acb.integral(f, a, a + 5) for a in range(-LIM, LIM, 5)), acb(0)).real * c
    cola = 2 * c * (-arb(LIM) ** 2 / 2).exp() / rp
    return s + arb(0, cola.upper())


def bola(x):
    return {"valor": float(x.mid()), "radio": float(x.rad())}


if __name__ == "__main__":
    out = {}
    for T, n in ((100, 21), (1000, 31)):
        e = [media_orden(T, i) for i in range(1, n + 1)]
        esp = [i * (e[i - 1] - e[i]) for i in range(1, n)]
        D = [esp[0]]
        for s in esp[1:]:
            D.append(D[-1] + s)
        assert all(bool(b > a) for a, b in zip(esp, esp[1:])), "espaciamientos no certificados como crecientes"
        k = {}
        for q in ("1/10", "3/10", "1", "3", "10"):
            a, b = (q.split("/") + ["1"])[:2]
            u = arb(int(a)) / int(b)
            j = next((j for j, d in enumerate(D) if bool(d > u)), None)
            if j is not None:
                assert j == 0 or bool(D[j - 1] < u)
                k[q] = j + 1
        coste10 = e[0] - sum(e[:10], arb(0)) / 10
        out[str(T)] = {"e1": bola(e[0]), "primer_espaciamiento": bola(esp[0]), "coste_k10": bola(coste10),
                       "espaciamientos_crecientes_hasta": n - 1, "k_optimo_por_delta_sobre_B_sigma": k}
        print(T, {a: b for a, b in out[str(T)].items()})
    x, y = arb(1) / 2, arb(99) / 100
    f = lambda n: x**n + y**n - (arb(9) / 10) ** n
    assert bool(f(3) < f(1)) and bool(f(25) > f(3)) and bool(f(1000) < f(25))
    out["khalaf"] = {"f1": bola(f(1)), "f3": bola(f(3)), "f25": bola(f(25)), "dos_extremos_interiores": True}
    (Path(__file__).resolve().parent.parent / "results/arb_certificates.json").write_text(json.dumps(out, indent=1) + "\n")
