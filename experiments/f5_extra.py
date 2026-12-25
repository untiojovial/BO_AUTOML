"""Análisis secundarios del estudio 2 que el protocolo pide o que se marcan como exploratorios.   python experiments/f5_extra.py"""
import json

import numpy as np

import f4_confirmatorio as f4
import f5_pequenos as f5

# el mismo problema con otro nombre en TabRepo, además de los que coinciden salvo mayúsculas
ALIAS = {"california": "houses"}

if __name__ == "__main__":
    J = lambda n: json.loads((f4.RAIZ / f"results/{n}.json").read_text())
    R, E = J("f5_confirmacion"), J("e1_conjuntos")
    vistos = {(x if isinstance(x, str) else x[0]).lower() for x in E["desarrollo"] + E["confirmacion"]}
    nombre = lambda r: r.split("/")[1]
    nuevo = {r: ALIAS.get(nombre(r), nombre(r)).lower() not in vistos for r in R["conjuntos"]}
    dif = lambda h, rival: {r: (c[h]["k20"] - rival(c[h])) / c["margen"] for r, c in R["conjuntos"].items()}
    P = {"S1": dif("A", lambda c: min(c["una"])), "S2": dif("B", lambda c: c["una"][-1])}
    S = {}
    for k, x in P.items():
        S[k] = {"nuevos": f4.signo([v for r, v in x.items() if nuevo[r]]), "vistos": f4.signo([v for r, v in x.items() if not nuevo[r]]),
                "clasificacion": f4.signo([v for r, v in x.items() if r.startswith("clf")]), "regresion": f4.signo([v for r, v in x.items() if r.startswith("reg")]),
                "sin_extremos": f4.signo([v for r, v in x.items() if min(R["conjuntos"][r]["A"]["una"]) < 1.1])}  # quita los que ni con parada fija mejoran a predecir la media
    S["nuevos"] = [nombre(r) for r in nuevo if nuevo[r]]
    S["T_mejor"] = {h: np.quantile([R["T"][int(np.argmin(c[h]["una"]))] for c in R["conjuntos"].values()], [0.25, 0.5, 0.75]).tolist() for h in "AB"}
    S["mejor_no_parar"] = {h: int(sum(int(np.argmin(c[h]["una"])) == len(R["T"]) - 1 for c in R["conjuntos"].values())) for h in "AB"}
    a = R["resumen"]["A_k20_menos_B_una"]
    S["A_k20_menos_B_una"] = {"pierde": a["n"] - a["gana"]}
    S["pct_A_k20_frente_a_B_una"] = float(np.median([100 * (c["A"]["k20"] / c["B"]["una"][-1] - 1) for c in R["conjuntos"].values()]))
    print(json.dumps({k: v for k, v in S.items()}, indent=1))
    (f4.RAIZ / "results/f5_extra.json").write_text(json.dumps(S, indent=1) + "\n")
