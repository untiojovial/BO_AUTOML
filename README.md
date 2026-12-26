# Sobreajuste de la validación en AutoML

Con poca validación, ¿es mejor parar antes la búsqueda o seguir y promediar las mejores configuraciones?

**Estado (26-12-2026): manuscrito preparado para *Machine Learning* (Springer), sin enviar y sin revisión humana.**

- **Se confirma la hipótesis principal.** Con 100 filas de validación, promediar las 20 mejores gana a quedarse con una en 39<!--@f4_confirmacion:analisis/azar_100_test/k20_frente_a/parada_ideal/gana--> de 44<!--@f4_confirmacion:analisis/azar_100_test/k20_frente_a/parada_ideal/n--> conjuntos reservados, aunque la búsqueda se parase en el mejor número fijo de pruebas para cada conjunto. La pérdida baja un 2,1<!--@f4_extra:azar_100_test/pct_frente_a_ideal*-1--> %.
- **Se repite con entrenamientos pequeños de verdad.** En un segundo estudio, con 400 filas para entrenar, gana en 21<!--@f5_confirmacion:hipotesis/S1/gana--> de 23<!--@f5_confirmacion:n--> conjuntos.
- **Con toda la validación apenas aporta** (0,3<!--@f4_extra:azar_toda_test/pct_frente_a_una*-1--> %). Ahí conviene un ensamblado voraz con pesos.
- **Solo se confirman cuatro de nueve hipótesis**, y una de ellas (ganar a Caruana) desaparece frente a una versión mejorada.
- **La tesis original no se sostiene:** ni el error de test acaba subiendo siempre, ni las diferencias entre familias de modelos explican dónde ocurre, ni funciona el detector previsto (`GUARD-AUTOML`).

| Documento | Contenido |
|---|---|
| [`paper/main.pdf`](paper/main.pdf) | Manuscrito (en inglés) |
| [`paper/information_sheet.pdf`](paper/information_sheet.pdf), [`paper/cover_letter.pdf`](paper/cover_letter.pdf) | Hoja informativa y carta para la revista |
| [`paper/REVIEWER_2_AUDIT.md`](paper/REVIEWER_2_AUDIT.md), [`paper/REVIEWER_3_AUDIT.md`](paper/REVIEWER_3_AUDIT.md) | Revisiones adversariales y correcciones |
| [`paper/SUBMISSION_CHECKLIST.md`](paper/SUBMISSION_CHECKLIST.md) | Qué falta para enviarlo |
| [`docs/PHASE4_RESULTS.md`](docs/PHASE4_RESULTS.md) | Resultados confirmatorios y comprobaciones posteriores |
| [`docs/STUDY2_RESULTS.md`](docs/STUDY2_RESULTS.md) | Resultados del estudio 2 |
| [`docs/PROTOCOL_EXPERIMENTS.md`](docs/PROTOCOL_EXPERIMENTS.md), [`docs/PROTOCOL_STUDY2.md`](docs/PROTOCOL_STUDY2.md), [`docs/E1_PROTOCOL.md`](docs/E1_PROTOCOL.md) | Protocolos congelados |
| [`docs/THEORY.md`](docs/THEORY.md), [`docs/LEAN_STATUS.md`](docs/LEAN_STATUS.md) | Teoría y verificación formal |
| [`docs/PHASE1_DISCOVERY.md`](docs/PHASE1_DISCOVERY.md) | Pilotos |
| [`docs/ERRATA_AND_KILLS.md`](docs/ERRATA_AND_KILLS.md) | Todo lo descartado, con su motivo |
| [`docs/PRIORITY_AUDIT.md`](docs/PRIORITY_AUDIT.md), [`docs/REUSE_AND_OVERLAP.md`](docs/REUSE_AND_OVERLAP.md) | Precedentes y solapamientos |

## Comprobar

```bash
uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m pytest -q tests                              # código
.venv/bin/python experiments/phase0_checks.py --verificar        # cifras de la Fase 0
.venv/bin/python paper/check_numbers.py                          # cifras del manuscrito y de los documentos
sha256sum -c docs/E1_PROTOCOL.sha256 docs/PROTOCOL_EXPERIMENTS.sha256 docs/PROTOCOL_STUDY2.sha256
(cd lean && lake build && lake env lean Axioms.lean)             # pruebas formales
```

Los datos de TabRepo no están en el repositorio: los descargan `experiments/e1_descarga.py` y `experiments/f4_descarga.py`. Los del estudio 2 los descarga `experiments/f5_pequenos.py`.
