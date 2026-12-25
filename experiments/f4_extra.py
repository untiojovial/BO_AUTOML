"""Análisis POSTERIORES (exploratorios) sobre los resultados confirmatorios.   python experiments/f4_extra.py   # results/f4_extra.json"""
import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

import f4_confirmatorio as f4

R = {d: r for d, r in json.loads((f4.RAIZ / "results/f4_confirmacion.json").read_text())["conjuntos"].items()}
out = {}
for c in ("azar_100_test", "azar_400_test", "azar_toda_test", "gp_ei_100_test"):
    q = {d: r for d, r in R.items() if c in r}
    una, k20 = (np.array([r[c][k] for r in q.values()]) for k in ("una", "k20"))
    m, tipo = np.array([r["margen"] for r in q.values()]), np.array([r["tipo"] for r in q.values()])
    car = np.array([r[c]["caruana_50"] for r in q.values()])
    ideal = una.min(1)
    g = (k20[:, -1] - ideal) / m
    out[c] = {"pct_frente_a_una": 100 * float(np.median(k20[:, -1] / una[:, -1] - 1)), "pct_frente_a_ideal": 100 * float(np.median(k20[:, -1] / ideal - 1)),
              "pct_caruana_frente_a_una": 100 * float(np.median(car / una[:, -1] - 1)),
              "caruana_menos_una": f4.signo((car - una[:, -1]) / m), "caruana_menos_ideal": f4.signo((car - ideal) / m), "caruana_menos_k20": f4.signo((car - k20[:, -1]) / m),
              "por_tipo": {t: {"n": int(np.sum(tipo == t)), "gana": int(np.sum(g[tipo == t] < 0)), "mediana": float(np.median(g[tipo == t]))} for t in ("binario", "multiclase", "regresion")},
              "correlacion_ot_ganancia": float(spearmanr((una[:, -1] - ideal) / m, (una[:, -1] - k20[:, -1]) / m)[0]),
              "T_ideal_mediano": float(np.median((f4.MARCAS if "azar" in c else f4.MARCAS_BO)[una.argmin(1)]))}
# de f4_robustez.json: en cuántos conjuntos la puntuación no ordena el riesgo de test dentro de las 50 mejores; OT de la media de 20, cruzado
Z = json.loads((f4.RAIZ / "results/f4_robustez.json").read_text())["conjuntos"].values()
S_, h_ = [1.0, 0.9, 0.5, 0.0], [1.0, 0.0, 1.0]  # ejemplo de curva en U: la mejor puntuada es mala y rara
out["ejemplo_U"] = {str(t): sum(h_[k] * (S_[k] ** t - S_[k + 1] ** t) for k in range(3)) for t in (1, 3, 20)}
out["robustez"] = {c: {"pendiente_no_positiva": int(sum(r[c]["B"] <= 0 for r in Z)), "n": len(Z),
                       "ot_k20_cruzado_prevalencia": int(sum((r[c]["k20_final"] - r[c]["k20_ideal_cruzada"]) / r["margen"] >= 0.1 for r in Z))} for c in ("100", "400", "toda")}
(f4.RAIZ / "results/f4_extra.json").write_text(json.dumps(out, indent=1) + "\n")
print(out.pop("robustez"), out.pop("ejemplo_U"))
for c, v in out.items():
    print(c, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in v.items() if not k.startswith("caruana")}, {k: (round(v[k]["mediana"], 3), v[k]["gana"], v[k]["p_signo"]) for k in v if k.startswith("caruana")})
