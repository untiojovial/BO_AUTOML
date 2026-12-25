"""Comprueba que cada cifra del manuscrito y de docs/ coincide con results/*.json. Sale con error si alguna no coincide.

En docs/ una cifra se etiqueta con un comentario invisible justo detrás:  0,63<!--@e1_fuego:dictamen/prevalencia-->
(admite «*100» al final para porcentajes). En el manuscrito todas las cifras son macros de paper/numbers.tex, que escribe este script,
o están en tablas que genera paper/make_tables.py y que aquí se vuelven a generar y comparar.
    python paper/check_numbers.py            # comprueba
    python paper/check_numbers.py --escribe  # regenera paper/numbers.tex a partir de paper/numbers.json
"""
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

R = Path(__file__).resolve().parent.parent


@lru_cache(None)
def datos(f):
    return json.loads((R / "results" / f"{f}.json").read_text())


def valor(ruta):
    f, p = ruta.split(":", 1)
    esc = 1.0
    if m := re.search(r"\*(-?[\d.e-]+)$", p):
        esc, p = float(m.group(1)), p[: m.start()]
    x = datos(f)
    for k in p.split("/"):
        x = len(x) if k == "#" else x[int(k)] if isinstance(x, list) else x[k]
    return x * esc if isinstance(x, (int, float)) and not isinstance(x, bool) else x


def formato(x, dec):
    if isinstance(x, str):
        return x
    if dec == "sci":
        a, b = f"{x:.1e}".split("e")
        return f"{a}\\times 10^{{{int(b)}}}"
    return f"{x:.{dec}f}"


def macros():
    M = json.loads((R / "paper/numbers.json").read_text())
    return "% Generado por paper/check_numbers.py: no editar.\n" + "".join(
        f"\\newcommand{{\\{k}}}{{\\ensuremath{{{formato(valor(r), d)}}}}}\n" for k, (r, d) in M.items())


def docs():
    n, mal = 0, []
    for f in [R / "README.md", *sorted((R / "docs").glob("*.md")), *sorted((R / "paper").glob("*.md"))]:
        for m in re.finditer(r"([−-]?\d[\d.]*(?:,\d+)?)<!--@([^>]+?)-->", f.read_text()):
            t = m.group(1).replace("−", "-").replace(".", "").replace(",", ".")
            dec = len(t.split(".")[1]) if "." in t else 0
            x = valor(m.group(2))
            n += 1
            if f"{x:.{dec}f}".replace("-0." + "0" * dec, "0." + "0" * dec) != t:
                mal.append(f"{f.name}: {m.group(1)} frente a {x} ({m.group(2)})")
    return n, mal


if __name__ == "__main__":
    n, mal = docs()
    print(f"docs/: {n} cifras comprobadas, {len(mal)} no coinciden")
    if (R / "paper/numbers.json").exists():
        t, f = macros(), R / "paper/numbers.tex"
        if "--escribe" in sys.argv:
            f.write_text(t)
        if not f.exists() or f.read_text() != t:
            mal.append("paper/numbers.tex no coincide con results/")
        sys.path.insert(0, str(R / "paper"))
        import make_tables

        for k, v in make_tables.tablas().items():
            if not (g := R / f"paper/tables/{k}.tex").exists() or g.read_text() != v:
                mal.append(f"paper/tables/{k}.tex no coincide con results/")
        tex = "".join(p.read_text() for p in sorted((R / "paper").glob("*.tex")) if p.name != "numbers.tex")
        M = json.loads((R / "paper/numbers.json").read_text())
        usadas = {k for k in M if re.search(r"\\" + k + r"(?![A-Za-z])", tex)}
        print(f"paper/: {len(M)} macros, {len(usadas)} usadas")
        mal += [f"macro sin usar: {k}" for k in set(M) - usadas]
        # cifras decimales escritas a mano fuera de tablas de notación, bibliografía y líneas marcadas con % fijo
        cuerpo = tex.split("\\begin{thebibliography}")[0]
        for l in cuerpo.splitlines():
            if "% fijo" not in l and not l.lstrip().startswith("%") and (c := re.findall(r"(?<![\w\\{.\[=-])\d+\.\d+(?!\w*(?:pt|em|cm|in|\\))", l)):
                mal.append(f"decimal a mano en el manuscrito: {c} en «{l.strip()[:90]}»")
    print(*mal, sep="\n")
    sys.exit(bool(mal))
