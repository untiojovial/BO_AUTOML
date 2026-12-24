# Sobreajuste de la validación en AutoML

Cuándo seguir buscando configuraciones, o ensamblar más modelos, empeora el resultado final.

**Estado (24-12-2026): Fase 0 cerrada, NO-GO para la tesis original.** Que el error de test siempre acabe subiendo con las iteraciones es falso en general, y la versión correcta ya está publicada (Gui et al. y Misra et al., 2026). Queda una vía más estrecha y sobre todo empírica: comprobar si las diferencias de ruido entre familias de modelos explican cuándo aparece el problema en datos reales. Depende de un pilotaje. La decisión es del autor.

| Documento | Contenido |
|---|---|
| [`docs/PRIORITY_AUDIT.md`](docs/PRIORITY_AUDIT.md) | Dictamen, precedentes y vía que queda abierta |
| [`docs/ERRATA_AND_KILLS.md`](docs/ERRATA_AND_KILLS.md) | Enunciados descartados, con prueba o contraejemplo |
| [`docs/REUSE_AND_OVERLAP.md`](docs/REUSE_AND_OVERLAP.md) | Solapamiento con los repositorios previos |
| `experiments/phase0_checks.py` | Recalcula las cifras de los documentos en unos segundos |

```bash
uv venv .venv && uv pip install --python .venv/bin/python numpy==2.5.5 scipy==1.18.1
.venv/bin/python experiments/phase0_checks.py --verificar
```
