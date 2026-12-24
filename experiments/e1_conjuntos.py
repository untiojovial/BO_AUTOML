"""Reparte los conjuntos de TabRepo entre desarrollo (E1) y confirmación (Fase 4). Solo usa nombres, formas y tamaños.

    TABREPO=carpeta python experiments/e1_conjuntos.py     # escribe results/e1_conjuntos.json
"""
import hashlib
import json
import os
import re
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REV = "0889d0cec8a962f6df44454b4d9b994ac3c9c5d2"
RAIZ = "2023_11_14/model_predictions"
BASE = f"https://huggingface.co/datasets/Tabrepo/tabrepo/resolve/{REV}/"
SIN_FAMILIA = ("FTTransformer", "TabPFN")  # no son búsqueda aleatoria: 7 y 3 configuraciones


# Series de conjuntos que son variantes del mismo problema: se conserva solo el primero por orden de hash.
SERIES = r"^(volcanoes-|OVA_|GAMETES_|wine|mfeat-|fri_c|delta_|BNG|visualizing_|rmftsa_|colleges|cpu_|bank(?=32nh|8FM))"


def abre(url):
    for k in range(6):
        try:
            return urllib.request.urlopen(url, timeout=120)
        except Exception:
            time.sleep(2 * 2**k)
    raise RuntimeError(url)


def arbol():
    url, out = f"https://huggingface.co/api/datasets/Tabrepo/tabrepo/tree/{REV}/{RAIZ}?recursive=true&limit=1000", {}
    while url:
        r = abre(url)
        out |= {x["path"]: x["size"] for x in json.load(r) if x["type"] == "file"}
        m = re.search(r'<([^>]+)>; rel="next"', r.headers.get("Link") or "")
        url = m and m.group(1)
    return out


if __name__ == "__main__":
    D = Path(os.environ["TABREPO"])
    tam = arbol()
    conjuntos = sorted({p.split("/")[2] for p in tam})

    def meta(d):
        f = D / d / "0" / "metadata.json"
        if not f.exists():
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(abre(BASE + urllib.parse.quote(f"{RAIZ}/{d}/0/metadata.json")).read())
        return json.loads(f.read_text())

    with ThreadPoolExecutor(6) as ex:
        M = dict(zip(conjuntos, ex.map(meta, conjuntos)))
    aptos = []
    for d, m in M.items():
        fam = {x.split("_")[0] for x in m["models"]} - set(SIN_FAMILIA)
        if m["pred_val_shape"][1] >= 1000 and tam[f"{RAIZ}/{d}/0/pred-val.dat"] <= 250e6 and len(fam) >= 8:
            aptos.append(d)
    aptos.sort(key=lambda d: hashlib.sha256(("AUTOML-OVERFIT/" + d).encode()).hexdigest())
    vistas, unicos = set(), []
    for d in aptos:
        g = re.match(SERIES, d, re.I)
        g = g.group(1).lower() if g else d
        if g not in vistas:
            vistas.add(g)
            unicos.append(d)
    aptos = unicos
    out = {"revision": REV, "aptos": len(aptos), "desarrollo": aptos[:40], "confirmacion": aptos[40:90],
           "filas": {d: M[d]["pred_val_shape"][1] for d in aptos[:90]},
           "MB": {d: round(tam[f"{RAIZ}/{d}/0/pred-val.dat"] / 1e6) for d in aptos[:90]}}
    Path(__file__).resolve().parent.parent.joinpath("results/e1_conjuntos.json").write_text(json.dumps(out, indent=1) + "\n")
    print(len(conjuntos), "conjuntos;", len(aptos), "aptos; MB desarrollo", sum(out["MB"][d] for d in out["desarrollo"]),
          "MB confirmación", sum(out["MB"][d] for d in out["confirmacion"]))
