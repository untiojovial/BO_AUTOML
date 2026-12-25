# Estado de la formalización

Lean 4.20.0 y Mathlib v4.20.0. Sin `sorry` ni `native_decide`. `lean/Axioms.lean` imprime los axiomas de cada teorema: solo `propext`, `Classical.choice` y `Quot.sound`.

| Teorema en Lean | Qué dice | En `THEORY.md` |
|---|---|---|
| `riesgo_eq` | La curva del elegido es una suma de exponenciales en $T$ | Teorema 1 |
| `sin_overtuning` | Si puntuar mejor implica ser mejor, buscar más no empeora | Teorema 1 |
| `testigo_en_U` | Ejemplo exacto de curva que baja y vuelve a subir | Teorema 1 |
| `ambiguedad` | Descomposición de la ambigüedad con pesos | Proposición 2 |
| `coste_succ_sub`, `k_optimo` | Regla exacta de cuántas promediar | Teorema 3 |
| `k_optimo_exponencial` | Forma cerrada con cola exponencial | Corolario 4 |
| `exp_cota`, `dividendo_log` | El dividendo logarítmico crece con la dispersión de las pérdidas | Teorema 6 |
| `rescate` | Cuándo la mezcla compensa haber cambiado a un modelo peor | Proposición 7 |
| `techo_diversidad` | Límite de la reducción de varianza | Teorema 8 |
| `mezcla_log`, `promedio_no_calibrado`, `stacking_sin_restringir` | Hechos auxiliares | Sección 4 |

**No formalizado:** la probabilidad detrás de los modelos (que los puestos sigan esa ley, los límites con $T\to\infty$), la $\kappa$ explícita, el corolario 5 y la proposición 9. Los teoremas del enunciado original de la especificación que resultaron falsos (la curva en U universal y las formas cerradas de $T^*$ y $\rho^*_{val}$) no se han formalizado: están en [`ERRATA_AND_KILLS.md`](ERRATA_AND_KILLS.md).

**Constantes certificadas con Arb** (`results/arb_certificates.json`): medias de los estadísticos de orden de 100 y 1.000 normales, crecimiento de los espaciamientos y $k^*$ del teorema 3, y el contraejemplo de K13.

## Reproducir

```bash
cd lean && lake exe cache get && lake build && lake env lean Axioms.lean
```

Si `releases.lean-lang.org` o Reservoir están bloqueados, el compilador se puede tomar de las *releases* de `leanprover/lean4` en GitHub; Mathlib ya se pide directamente a GitHub en `lakefile.toml`.
