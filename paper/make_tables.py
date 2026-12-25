"""Tablas del manuscrito a partir de results/*.json.   python paper/make_tables.py    (check_numbers.py comprueba que están al día)"""
import json
from pathlib import Path

R = Path(__file__).resolve().parent.parent
J = lambda f: json.loads((R / f"results/{f}.json").read_text())
CAB = "% Generado por paper/make_tables.py: no editar.\n"
esc = lambda s: s.replace("_", r"\_")


def num(x, d=3, signo=False):
    s = f"{x:+.{d}f}" if signo else f"{x:.{d}f}"
    return f"${s}$"


def p_(x):
    if x >= 0.001:
        return f"${x:.4f}$"
    a, b = f"{x:.1e}".split("e")
    return rf"${a}\times10^{{{int(b)}}}$"


def tabla(cols, cab, filas):
    return CAB + rf"\begin{{tabular}}{{{cols}}}\toprule" + "\n" + " & ".join(cab) + r" \\ \midrule" + "\n" + "\n".join(" & ".join(f) + r" \\" for f in filas) + "\n" + r"\bottomrule\end{tabular}" + "\n"


REGLAS = {"parada_ideal": "Best fixed stopping (hindsight)", "sin_parada": "Single best, no stopping", "guard_rademacher": "GUARD, Rademacher stop", "guard_bootstrap": "GUARD, bootstrap stop",
          "guard_k": "GUARD, estimated $k$", "penaliza_error_tipico": "Standard-error penalty", "contraccion_familia": "Family shrinkage", "thresholdout": "Thresholdout",
          "caruana_50": "Greedy ensemble, 50 steps", "stacking": "Convex stacking", "media_de_todas": "Average of all", "k5": "Average of top 5", "k10": "Average of top 10",
          "k50": "Average of top 50", "k100": "Average of top 100"}


def hipotesis():
    C, D = J("f4_confirmacion")["hipotesis"], J("f4_desarrollo")["hipotesis"]
    T = {"H1": r"Overtuning $\ge0.10$ in more than 10\% of datasets", "H2": "Top-20 average beats best fixed stopping", "H3": "Top-20 average has less overtuning", "H4": "Top-20 average beats all three GUARD rules",
         "H5": "Top-20 average beats greedy ensemble", "H6": "As H2, with Bayesian optimization", "H7": "Beats single best, all validation rows"}
    return tabla("llrrrl", ["", "Statement", "Pilot effect", "Effect", r"$p_{\mathrm{Holm}}$", "Confirmed"],
                 [[k, t, "--" if D[k]["efecto_mediano"] is None else num(D[k]["efecto_mediano"]), "--" if C[k]["efecto_mediano"] is None else num(C[k]["efecto_mediano"]), p_(C[k]["p_holm"]),
                   r"\textbf{yes}" if C[k]["se_confirma"] else "no"] for k, t in T.items()])


def comparaciones(celdas, claves=None):
    A = J("f4_confirmacion")["analisis"]
    f = []
    for k, n in REGLAS.items():
        if k not in A[celdas[0]]["k20_frente_a"] or (claves and k not in claves):
            continue
        fila = [n]
        for c in celdas:
            v = A[c]["k20_frente_a"].get(k)
            fila += [num(v["mediana"]), f"$[{v['ic95_mediana'][0]:.2f},{v['ic95_mediana'][1]:.2f}]$", f"{v['gana']}/{v['n']}"] if v else ["--", "--", "--"]
        f.append(fila)
    return tabla("l" + "rcr" * len(celdas), ["Rival"] + ["Median", "95\\% CI", "Wins"] * len(celdas), f)


def bo():
    A = J("f4_confirmacion")["analisis"]["gp_ei_100_test"]["k20_frente_a"]
    n = REGLAS | {"makarova": "Stopping rule of Makarova et al."}
    return tabla("lrcr", ["Rival", "Median", "95\\% CI", "Wins"], [[n[k], num(v["mediana"]), f"$[{v['ic95_mediana'][0]:.2f},{v['ic95_mediana'][1]:.2f}]$", f"{v['gana']}/{v['n']}"] for k, v in A.items()])


def e1():
    a, b = J("e1_fuego")["dictamen"], J("f4_replica_e1")["dictamen"]
    v = lambda s: f"${s['valor']:.2f}$ $[{s['ic95'][0]:.2f},{s['ic95'][1]:.2f}]$"
    f = [["Datasets", str(a["conjuntos"]), str(b["conjuntos"])], [r"C1: datasets with overtuning $\ge0.10$", str(a["material"]), str(b["material"])],
         ["C2: family model vs.\\ observed", v(a["spearman_completo"]), v(b["spearman_completo"])], ["\\textbf{C3: same, partial on noise-to-signal}", v(a["parcial"]), v(b["parcial"])],
         ["Noise-to-signal ratio alone", v(a["spearman_ruido_senal"]), v(b["spearman_ruido_senal"])], ["Shuffled family labels", v(a["spearman_barajado"]), v(b["spearman_barajado"])],
         ["Ceiling: same procedure, other rows", v(a["spearman_techo"]), v(b["spearman_techo"])], ["Preregistered verdict", "not supported", "not supported"]]
    return tabla("lcc", ["", "Development (preregistered)", "Reserved (replication)"], f)


def familias():
    d = J("e1_fuego")
    S = {"50 rows": d["secundarios"]["principal_m50"], "100 rows (primary)": d["dictamen"], "200 rows": d["secundarios"]["principal_m200"], "100 rows, zero-one loss": d["secundarios"]["error_m100"]}
    v = lambda s: f"${s['valor']:.2f}$ $[{s['ic95'][0]:.2f},{s['ic95'][1]:.2f}]$"
    return tabla("lrrrr", ["Setting", "Datasets", r"$\mathrm{OT}\ge0.10$", "C2", "C3"], [[k, str(x["conjuntos"]), str(x["material"]), v(x["spearman_completo"]), v(x["parcial"])] for k, x in S.items()])


def adaptativo():
    d = J("f1_adaptativo")["celdas"]
    s = [x for x in d if x["senal"] == 1.0]
    r = [x for x in d if x["senal"] == 0.0]
    return tabla("lrrrrr", [r"Spectral decay $\alpha$"] + [f"${x['alfa']:g}$" for x in s],
                 [[f"{n}, $T={t}$"] + [num(x[f"cociente_T{t}"], 2) for x in q] for n, q in (("Noise only", r), ("Signal and noise", s)) for t in (16, 64)])


def particion():
    d = J("f1_particion")["resumen"]
    n = {"retencion_0.1": r"Hold-out 10\%", "retencion_0.2": r"Hold-out 20\%", "retencion_0.33": r"Hold-out 33\%", "retencion_0.5": r"Hold-out 50\%", "K_2": "2-fold", "K_5": "5-fold", "K_10": "10-fold"}
    return tabla("lrrr", ["Scheme", "Median regret", "Mean regret", "Better than 5-fold"], [[t, num(d[k]["arrepentimiento_mediano"], 2), num(d[k]["arrepentimiento_medio"], 2), "--" if k == "K_5" else f"{d[k]['mejor_que_K5']}/18"] for k, t in n.items()])


def zonas():
    d = J("f1_test_exterior")["resumen"]
    f = []
    for m in ("100", "400", "1600"):
        a, b = d[m]["fuera_de_pliegue"], d[m]["test"]
        f.append([m, num(a["k20_menos_ideal"]["mediana"], 2), f"{a['k20_menos_ideal']['gana']}/{a['n']}", num(b["k20_menos_ideal"]["mediana"], 2), f"{b['k20_menos_ideal']['gana']}/{b['n']}"])
    return tabla("rrrrr", ["Validation rows", "Out-of-fold", "Wins", "Outer test", "Wins"], f)


def practica():
    d = J("f4_extra")
    f = []
    for c, n in (("azar_100_test", "100 rows, random"), ("gp_ei_100_test", "100 rows, GP-EI"), ("azar_400_test", "400 rows, random"), ("azar_toda_test", "All rows, random")):
        v = d[c]
        f.append([n, num(v["pct_frente_a_una"], 1), num(v["pct_frente_a_ideal"], 1), num(v["pct_caruana_frente_a_una"], 1), num(v["caruana_menos_k20"]["mediana"]), f"{v['caruana_menos_k20']['gana']}/{v['caruana_menos_k20']['n']}"])
    return tabla("lrrrrr", ["Setting", "Top-20 vs.\\ single", "Top-20 vs.\\ fixed", "Greedy vs.\\ single", "Greedy $-$ top-20", "Wins"], f)


def robustez():
    d = J("f4_robustez")["resumen"]
    F = {"k20_menos_ideal": "Best fixed stopping", "k20_menos_ideal_cruzada": "Best fixed stopping, cross-fitted", "k20_menos_ideal_por_repeticion": "Per-run oracle", "k20_menos_caruana": "Basic greedy ensemble",
         "k20_menos_caruana_mejorado": "Improved greedy ensemble"}
    return tabla("lrrrrrr", ["Rival", "100 rows", "Wins", "400 rows", "Wins", "All rows", "Wins"], [[n] + [x for c in ("100", "400", "toda") for x in (num(d[c][k]["mediana"]), f"{d[c][k]['gana']}/{d[c][k]['n']}")] for k, n in F.items()])


def conjuntos():
    D = J("f4_confirmacion")["conjuntos"]
    f = []
    for d in sorted(D, key=str.lower):
        r = D[d]
        m = r["margen"]
        g = lambda c, k: r[c][k][-1] if isinstance(r[c][k], list) else r[c][k]
        a = "azar_100_test"
        i = min(r[a]["una"])
        t = "azar_toda_test"
        n = d if len(d) < 32 else d[:29] + "..."
        f.append([esc(n), {"binario": "bin", "multiclase": "multi", "regresion": "reg"}[r["tipo"]], str(r["filas"]), str(r["filas_test"]), num(g(a, "una"), 4), num(i, 4), num(g(a, "k20"), 4), num(g(a, "caruana_50"), 4),
                  num((g(a, "k20") - i) / m, 2), num((g(t, "k20") - g(t, "una")) / m, 2)])
    cab = ["Dataset", "Task", "Val.", "Test", "Single", "Fixed", "Top-20", "Greedy", r"$\Delta_{100}$", r"$\Delta_{\mathrm{all}}$"]
    return (CAB + r"\begin{longtable}{llrrrrrrrr}\caption{Outer-test risk by dataset, 100 validation rows and random search. $\Delta_{100}$: top-20 minus best fixed stopping, in margins. "
            r"$\Delta_{\mathrm{all}}$: top-20 minus single best when all validation rows are used.}\label{tab:datasets}\\ \toprule " + " & ".join(cab) + r" \\ \midrule \endfirsthead \toprule " + " & ".join(cab) +
            r" \\ \midrule \endhead \bottomrule \endfoot" + "\n" + "\n".join(" & ".join(x) + r" \\" for x in f) + "\n" + r"\end{longtable}" + "\n")


def estudio2():
    d = J("f5_confirmacion")["resumen"]
    F = {"parada_fija": "Best fixed stopping (hindsight)", "una": "Single best, no stopping", "caruana": "Basic greedy ensemble", "caruana_mejorado": "Improved greedy ensemble", "k5": "Average of top 5", "k10": "Average of top 10",
         "k50": "Average of top 50", "todas": "Average of all"}
    return tabla("l" + "rcr" * 2, ["Rival"] + ["Median", "95\\% CI", "Wins"] * 2,
                 [[n] + [x for h in "AB" for v in [d[h]["k20_menos"][k]] for x in (num(v["mediana"]), f"$[{v['ic95_mediana'][0]:.2f},{v['ic95_mediana'][1]:.2f}]$", f"{v['gana']}/{v['n']}")] for k, n in F.items()])


def tablas():
    return {"hypotheses": hipotesis(), "main": comparaciones(["azar_100_test", "azar_400_test"]), "oof": comparaciones(["azar_100_oof", "azar_400_oof"]), "all": comparaciones(["azar_toda_test"]), "bo": bo(),
            "e1": e1(), "adaptive": adaptativo(), "split": particion(), "zones": zonas(), "practice": practica(), "robust": robustez(), "family": familias(), "datasets": conjuntos(), "study2": estudio2()}


if __name__ == "__main__":
    for n, t in tablas().items():
        (R / f"paper/tables/{n}.tex").write_text(t)
