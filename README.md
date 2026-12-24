# When does more AutoML hurt?

Teoría del sobreajuste de la validación en AutoML: cuándo seguir buscando configuraciones empeora el modelo elegido.

**Estado (24-12-2026): Fase 0 cerrada, GO condicionado.** La tesis de partida (que el error de test siempre acaba subiendo con el número de iteraciones) es falsa en general. Ocurre cuando las familias de modelos tienen errores de validación distintos. Falta que el autor acepte la reformulación antes de la Fase 1.

| Documento | Contenido |
|---|---|
| [`docs/PRIORITY_AUDIT.md`](docs/PRIORITY_AUDIT.md) | Dictamen, precedentes y reformulación propuesta |
| [`docs/ERRATA_AND_KILLS.md`](docs/ERRATA_AND_KILLS.md) | Enunciados descartados, con prueba o contraejemplo |
| [`docs/REUSE_AND_OVERLAP.md`](docs/REUSE_AND_OVERLAP.md) | Solapamiento con los repositorios previos |
| `experiments/phase0_checks.py` | Recalcula las cifras de los documentos en unos segundos |

```bash
uv venv .venv && uv pip install --python .venv/bin/python numpy==2.5.5 scipy==1.18.1
.venv/bin/python experiments/phase0_checks.py --verificar
```
