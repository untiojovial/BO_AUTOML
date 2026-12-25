# Protocolo confirmatorio (Fase 4)

Fecha: 25-12-2026. Escrito y publicado **antes de descargar las predicciones de los 50 conjuntos reservados**. Las huellas SHA-256 de este texto, del código y de la lista están en `docs/PROTOCOL_EXPERIMENTS.sha256`.

## Pregunta

Cuando se eligen configuraciones con poca validación, ¿es mejor promediar las 20 mejores que quedarse con una, **aunque se conociera el momento ideal de parar la búsqueda**?

## Qué se había visto

- De los 50 conjuntos reservados: nombre, tamaño y lista de modelos. Ninguna predicción, etiqueta ni error.
- Todo se decidió con los 40 de desarrollo, incluido $k=20$. El mismo programa se ensayó con ellos: `results/f4_desarrollo.json`. Esos resultados no cuentan como confirmación.
- El autor usó en `BO-ANTIPINSKER` las tablas de error agregado de TabRepo.

## Datos

- Los 50 conjuntos `confirmacion` de `results/e1_conjuntos.json`, fijados en `367badd`. TabRepo, revisión `0889d0ce…`, pliegue 0.
- **Exclusión:** un conjunto se retira si más del 2 % de sus configuraciones tiene todas las predicciones a cero, en validación o en test: es un archivo truncado en origen. En desarrollo les pasa a `volcanoes-a3`, `wilt` y `topo_2_1`. Se informa de cada retirada.

## Dónde se mide el riesgo

**En el test exterior de TabRepo**, que no interviene en ninguna selección. Es la medida principal y la más exigente: ahí cada configuración ya es la media de una bolsa de modelos, así que promediar configuraciones aporta menos.

Como secundaria se mide también en las filas de validación no usadas («oof»), donde cada fila la predice un solo modelo. En desarrollo esa medida daba una ventaja unas tres veces mayor. Usarla como principal habría exagerado el resultado.

## Celdas

| Celda | Búsqueda | Filas para elegir | Repeticiones |
|---|---|---|---|
| **azar_100** (principal) | 1.000 pruebas al azar | 100 | 40 |
| azar_400 | igual | 400 (conjuntos con ≥ 800) | 40 |
| gp_ei_100 | GP-EI, 200 pruebas | 100 | 16 |
| azar_toda | 1.000 al azar | toda la validación, hasta 4.000 | 10 |

`azar_toda` es el caso corriente: se elige con toda la validación disponible.

## Reglas comparadas

- **k20:** media simple de las predicciones de las 20 mejores en validación.
- **sin_parada:** la mejor al final. **parada_ideal:** una sola, parando en el $T$ de la rejilla con menor riesgo medio en ese conjunto. Usa información que nadie tendría, así que es la parada fija más favorable posible.
- **GUARD-AUTOML**, tres versiones: parada por complejidad de Rademacher de los residuos, parada por *bootstrap* y $k$ elegido corrigiendo el optimismo.
- Caruana con 50 pasos, *stacking* convexo, *Thresholdout*, penalización por error típico, contracción por familia, media de todas, $k\in\{5,10,50,100\}$ y, en GP-EI, la parada de Makarova et al. (2022).

Pérdida: logarítmica en clasificación, cuadrática normalizada en regresión. Las diferencias se dan en unidades del **margen** del conjunto: riesgo mediano menos cuantil 1 % de las configuraciones.

## Hipótesis

| | Enunciado | Celda |
|---|---|---|
| **H1** | Más del 10 % de los conjuntos tiene $\mathrm{OT}\ge0{,}10$ al quedarse con una | azar_100 |
| **H2** (principal) | k20 tiene menos riesgo que la parada ideal | azar_100 |
| **H3** | k20 tiene menos *overtuning* que quedarse con una | azar_100 |
| **H4** | k20 gana a **las tres** versiones de GUARD | azar_100 |
| **H5** | k20 gana a Caruana con 50 pasos | azar_100 |
| **H6** | k20 gana a la parada ideal también con búsqueda bayesiana | gp_ei_100 |
| **H7** | k20 gana a quedarse con una, eligiendo con toda la validación | azar_toda |

Todas se miden en el test exterior.

**Prueba:** binomial exacta en H1 y del signo, de una cola, en las demás; la unidad es el conjunto de datos. Corrección de Holm sobre las siete, $\alpha=0{,}05$.

**Se da por confirmada** una hipótesis solo si $p_{\mathrm{Holm}}<0{,}05$ **y** la diferencia mediana es de al menos 0,05 márgenes a favor (H1 no tiene este segundo requisito). H4 toma el peor de los tres casos.

## Secundarios, sin decisión

Celda azar_400, la medida «oof», los demás $k$, *stacking*, las otras reglas, medias además de medianas, y la repetición del análisis E1 con estos conjuntos.

## Compromisos

- Se informa de las siete hipótesis, salgan como salgan, con este código y sin cambiar umbrales.
- Si H2 falla, el manuscrito lo dice en el resumen.
- Todo análisis posterior se marca como exploratorio.
- H7 no se cumplía en el ensayo con los conjuntos de desarrollo. Se mantiene porque es el caso que más importa en la práctica, y se informará igual.

## Límites conocidos

La validación pequeña se simula tomando 100 filas de las predicciones fuera de pliegue: los modelos se entrenaron con más datos de los que habría en un problema con solo 100 filas de validación. Los conjuntos son de una sola colección y un solo pliegue.
