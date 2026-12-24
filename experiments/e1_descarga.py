"""Descarga las predicciones de un grupo de conjuntos.  TABREPO=carpeta python experiments/e1_descarga.py desarrollo"""
import json
import os
import sys
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from e1_conjuntos import BASE, RAIZ, abre

D = Path(os.environ["TABREPO"])
G = json.loads((Path(__file__).resolve().parent.parent / "results/e1_conjuntos.json").read_text())


def baja(x):
    d, n = x
    f = D / d / "0" / n
    if not f.exists():
        tmp = f.with_suffix(f.suffix + ".tmp")
        r = abre(BASE + urllib.parse.quote(f"{RAIZ}/{d}/0/{n}"))
        with open(tmp, "wb") as g:
            while b := r.read(1 << 22):
                g.write(b)
        assert int(r.headers.get("Content-Length") or tmp.stat().st_size) == tmp.stat().st_size, f
        tmp.rename(f)
    return f.stat().st_size


with ThreadPoolExecutor(6) as ex:
    b = sum(ex.map(baja, [(d, n) for d in G[sys.argv[1]] for n in ("label-val.csv.zip", "pred-val.dat")]))
print(f"{len(G[sys.argv[1]])} conjuntos, {b / 1e9:.2f} GB")
