"""Figuras del manuscrito a partir de results/*.json.   python paper/make_figures.py"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

R = Path(__file__).resolve().parent.parent
D = json.loads((R / "results/f4_confirmacion.json").read_text())
AZUL, NARANJA, AGUA, TINTA, GRIS, REJA = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e7e7e7"
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.edgecolor": "#c2c2c2", "axes.labelcolor": GRIS, "xtick.color": GRIS, "ytick.color": GRIS,
                     "text.color": TINTA, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": REJA, "grid.linewidth": 0.6,
                     "axes.axisbelow": True, "lines.linewidth": 1.8, "legend.frameon": False, "pdf.fonttype": 42, "axes.titlesize": 9.5, "axes.titlelocation": "left"})


def guarda(f, n):
    f.savefig(R / f"paper/figures/{n}.pdf", bbox_inches="tight", metadata={"CreationDate": None, "ModDate": None})
    plt.close(f)


def curvas():
    T = np.unique(np.round(np.geomspace(1, 1000, 30)).astype(int))
    f, ax = plt.subplots(1, 3, figsize=(7.0, 2.7), sharey=True)
    for a, (c, t) in zip(ax, (("azar_100_test", "100 validation rows"), ("azar_400_test", "400 validation rows"), ("azar_toda_test", "All validation rows"))):
        q = [r for r in D["conjuntos"].values() if c in r]
        base = np.array([min(r[c]["una"]) for r in q])
        m = np.array([r["margen"] for r in q])
        for k, col, n in (("una", NARANJA, "Single best"), ("k20", AZUL, "Average of top 20")):
            y = (np.array([r[c][k] for r in q]) - base[:, None]) / m[:, None]
            lo, me, hi = np.quantile(y, [0.25, 0.5, 0.75], 0)
            a.fill_between(T, lo, hi, color=col, alpha=0.10, lw=0)
            a.plot(T, me, color=col, label=n, solid_capstyle="round")
        a.axhline(0, color=GRIS, lw=1.1, ls=(0, (5, 3)))
        a.set_xscale("log")
        a.set_ylim(-0.4, 0.8)
        a.set_title(t)
        a.set_xlabel("Configurations tried")
    ax[0].set_ylabel("Test risk minus best fixed stopping (margins)")
    ax[2].text(1.1, -0.045, "best fixed stopping", color=GRIS, fontsize=7.5, va="top")
    f.legend(*ax[0].get_legend_handles_labels(), loc="upper center", ncol=2, fontsize=8, bbox_to_anchor=(0.5, 1.07))
    guarda(f, "curves")


def bosque():
    N = {"parada_ideal": "Best fixed stopping (hindsight)", "sin_parada": "Single best, no stopping", "guard_rademacher": "GUARD, Rademacher stop", "guard_bootstrap": "GUARD, bootstrap stop",
         "guard_k": "GUARD, estimated $k$", "penaliza_error_tipico": "Standard-error penalty", "contraccion_familia": "Family shrinkage", "thresholdout": "Thresholdout",
         "caruana_50": "Greedy ensemble, 50 steps", "stacking": "Convex stacking", "k5": "Average of top 5", "k10": "Average of top 10", "k50": "Average of top 50", "k100": "Average of top 100"}
    f, ax = plt.subplots(1, 2, figsize=(7.0, 4.0), sharey=True)
    y = np.arange(len(N))[::-1]
    for a, (c, t) in zip(ax, (("azar_100_test", "100 validation rows"), ("azar_400_test", "400 validation rows"))):
        A = D["analisis"][c]["k20_frente_a"]
        for i, k in zip(y, N):
            v = A[k]
            a.plot(v["ic95_mediana"], [i, i], color=AZUL, lw=1.6, solid_capstyle="round")
            a.plot(v["mediana"], i, "o", ms=6.5, color=AZUL, mec="white", mew=1.2)
            a.text(0.13, i, f"{v['gana']}/{v['n']}", va="center", fontsize=7.5, color=GRIS)
        a.axvline(0, color="#c2c2c2", lw=1)
        a.set_xlim(-0.66, 0.25)
        a.set_title(t)
        a.text(0.13, len(N) - 0.35, "wins", fontsize=7.5, color=GRIS, style="italic")
        a.set_xlabel("Risk of top-20 average minus rival (margins)")
        a.grid(axis="y", visible=False)
    ax[0].set_yticks(y, N.values())
    ax[0].tick_params(axis="y", length=0, labelcolor=TINTA)
    ax[1].tick_params(axis="y", length=0)
    guarda(f, "forest")


def por_conjunto():
    f, ax = plt.subplots(figsize=(7.0, 2.6))
    for c, col, n, mk in (("azar_100_test", AZUL, "100 validation rows", "o"), ("azar_toda_test", NARANJA, "All validation rows", "s")):
        x = np.sort([(r[c]["k20"][-1] - min(r[c]["una"])) / r["margen"] for r in D["conjuntos"].values() if c in r])
        ax.plot(np.arange(1, len(x) + 1), x, mk, ms=5, color=col, mec="white", mew=0.7, label=n)
    ax.axhline(0, color=GRIS, lw=1.1, ls=(0, (5, 3)))
    ax.set_xlabel("Datasets, each series sorted by its own difference")
    ax.set_ylabel("Top-20 average minus best\nfixed stopping (margins)")
    ax.legend(loc="upper left", fontsize=8)
    guarda(f, "datasets")


def cuantas():
    Z = json.loads((R / "results/f4_robustez.json").read_text())
    f, ax = plt.subplots(1, 2, figsize=(7.0, 2.9))
    rng = np.random.default_rng(0)
    for c, col, mk, n in (("100", AZUL, "o", "100 rows"), ("400", NARANJA, "s", "400 rows"), ("toda", AGUA, "^", "All rows")):
        k = np.array(Z["resumen"][c]["curva_k"]["k"])
        ax[0].plot(k, Z["resumen"][c]["curva_k"]["cuartiles"][1], color=col, marker=mk, ms=4.5, mec="white", mew=0.7, label=n)
        q = [r for r in Z["conjuntos"].values() if c in r]
        x, y = np.array([r[c]["k_teoria"] for r in q]), np.array([k[int(np.argmin(r[c]["ks"]))] for r in q])
        j = lambda v: v * np.exp(rng.uniform(-0.09, 0.09, len(v)))
        ax[1].plot(j(x), j(y), mk, ms=5, color=col, mec="white", mew=0.7, label=n)
    ax[0].axhline(0, color=GRIS, lw=1.1, ls=(0, (5, 3)))
    ax[1].plot([1, 200], [1, 200], color=GRIS, lw=1.1, ls=(0, (5, 3)))
    for a in ax:
        a.set_xscale("log")
        a.set_xticks([1, 5, 20, 50, 200], ["1", "5", "20", "50", "200"])
        a.minorticks_off()
    ax[1].set_yscale("log")
    ax[1].set_yticks([1, 5, 20, 50, 200], ["1", "5", "20", "50", "200"])
    ax[1].minorticks_off()
    ax[0].set_title("Risk by number averaged")
    ax[0].set_xlabel("Number averaged, $k$")
    ax[0].set_ylabel("Minus best fixed stopping (margins)")
    ax[1].set_title("Model against data")
    ax[1].set_xlabel("$k$ from the model")
    ax[1].set_ylabel("Best $k$ in the data")
    f.legend(*ax[0].get_legend_handles_labels(), loc="upper center", ncol=3, fontsize=8, bbox_to_anchor=(0.5, 1.07))
    f.subplots_adjust(wspace=0.28)
    guarda(f, "howmany")


def ley():
    import sys

    sys.path.insert(0, str(R / "experiments"))
    from f3_arb import media_orden

    f, ax = plt.subplots(1, 2, figsize=(7.0, 2.6))
    q = np.linspace(0.05, 6, 300)
    for T, col, dy in ((1000, AZUL, 0), (100, NARANJA, 0)):
        e = np.array([float(media_orden(T, i).mid()) for i in range(1, 23)])
        k = np.arange(1, 22)
        ax[0].plot(k[:20], [e[0] - e[:j].mean() for j in k[:20]], color=col, label=f"$T={T:,}$".replace(",", "{,}"))
        D_ = np.cumsum(k * (e[:-1] - e[1:]))
        ax[1].step(q, [int(np.argmax(D_ > z)) + 1 if D_[-1] > z else np.nan for z in q], color=col, where="post", label=f"$T={T:,}$".replace(",", "{,}"))
    ax[0].set_xlabel("Number averaged, $k$")
    ax[0].set_xticks([1, 5, 10, 15, 20])
    ax[0].set_title("Selection cost of averaging $k$")
    ax[0].set_ylabel("Cost in units of $B\\sigma$")
    ax[1].set_title("Optimal $k$")
    ax[1].set_xlabel("Diversity dividend, $\\delta/(B\\sigma)$")
    ax[1].set_ylabel("$k^*$")
    ax[1].set_yticks([1, 5, 10, 15])
    f.subplots_adjust(wspace=0.28)
    f.legend(*ax[0].get_legend_handles_labels(), loc="upper center", ncol=2, fontsize=8, bbox_to_anchor=(0.5, 1.09))
    guarda(f, "law")


if __name__ == "__main__":
    for g in (curvas, bosque, por_conjunto, cuantas, ley):
        g()
