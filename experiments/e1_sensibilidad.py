"""Sensibilidad de E1 (EXPLORATORIO, no estaba en el protocolo): sin los conjuntos cuyo archivo está truncado en origen."""
import json
import warnings

import e1_fuego as e1

TRUNCADOS = ("volcanoes-a3", "wilt")  # 81 % y 36 % de configuraciones con todas las predicciones a cero en el archivo publicado

if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    f = e1.RAIZ / "results/e1_fuego.json"
    R = {d: r for d, r in json.loads(f.read_text())["conjuntos"].items() if d not in TRUNCADOS}
    out = {"sin": TRUNCADOS, "principal_m100": e1.dictamen(R), "error_m100": e1.dictamen(R, "error")}
    (e1.RAIZ / "results/e1_sensibilidad.json").write_text(json.dumps(out, indent=1) + "\n")
    for k in ("principal_m100", "error_m100"):
        s = out[k]
        print(k, s["conjuntos"], f"prev={s['prevalencia']:.2f}", {q: (round(s[q]["valor"], 2), [round(v, 2) for v in s[q]["ic95"]]) for q in ("spearman_completo", "spearman_techo", "spearman_ruido_senal", "parcial")}, s["C1"], s["C2"], s["C3"], s["E1"])
