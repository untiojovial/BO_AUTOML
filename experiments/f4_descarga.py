"""Descarga lo que falta de un grupo: validación y test.  TABREPO=carpeta python experiments/f4_descarga.py desarrollo|confirmacion"""
import json
import os
import sys
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from e1_conjuntos import BASE, RAIZ, abre

D = Path(os.environ["TABREPO"])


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


if __name__ == "__main__":
    G = json.loads((Path(__file__).resolve().parent.parent / "results/e1_conjuntos.json").read_text())[sys.argv[1]]
    with ThreadPoolExecutor(5) as ex:
        b = sum(ex.map(baja, [(d, n) for d in G for n in ("label-val.csv.zip", "pred-val.dat", "label-test.csv.zip", "pred-test.dat")]))
    print(f"{len(G)} conjuntos, {b / 1e9:.2f} GB")
