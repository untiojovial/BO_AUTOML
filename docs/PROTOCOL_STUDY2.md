# Protocolo del estudio 2: validación pequeña de verdad

Escrito el 25-12-2026, **después** de conocer los resultados del estudio 1 y **antes** de descargar los 23 conjuntos de la lista. La huella SHA-256 de este texto y del código está en `PROTOCOL_STUDY2.sha256`.

## Por qué

En el estudio 1 la validación pequeña era simulada: se tomaban 100 filas de predicciones de modelos entrenados con muchas más. Aquí los modelos se entrenan con pocas filas, y los datos salen de otra colección.

## Datos

`inria-soda/tabular-benchmark` en Hugging Face, revisión `8d0ff9103525b7e3579b180230fddb3186258301`. La lista, escrita en `experiments/f5_pequenos.py`, sigue estas reglas:

- se quitan los 18 conjuntos del piloto 1D y los archivos de más de 100 MB;
- de los que aparecen dos veces se toma una sola versión: clasificación antes que regresión y numérica antes que categórica;
- quedan **23**: 8 de clasificación binaria y 15 de regresión. Si alguno no se puede descargar o falla, se dice y se cuenta como derrota.

Varios de estos conjuntos también están en TabRepo y salieron en el estudio 1. Es otro montaje, pero no son problemas nuevos para el autor. Se informará aparte de los que no estaban en el estudio 1.

## Montaje

- Se sortean 500 filas para elegir y entrenar, y hasta 2.000 distintas para el test. Cuatro sorteos por conjunto.
- 240 configuraciones por conjunto, 40 de cada una de seis familias: lineal, vecinos, bosques, *gradient boosting*, red neuronal y máquina de vectores.
- **Brazo A, retención.** Reparto 400/100. Se elige con 100 filas y se mide el modelo entrenado con 400. Los cinco pliegues dan cinco repartos por sorteo.
- **Brazo B, validación cruzada de cinco pliegues.** Se elige con las 500 filas fuera de pliegue y se mide la media de los cinco modelos.
- Búsqueda al azar sin repetición. El riesgo de quedarse con una tras $T$ pruebas se promedia de forma exacta sobre el orden. Al final se han probado las 240.
- Pérdida logarítmica en clasificación, y cuadrática partida por la varianza del test en regresión. Unidad: el margen, que aquí es la mediana menos el cuantil 1 % del riesgo de test de las 240 en el brazo A.

## Hipótesis

| | Enunciado |
|---|---|
| **S1** (principal) | Brazo A: la media de las 20 mejores tiene menos riesgo que quedarse con una parando en el mejor $T$ fijo de cada conjunto |
| **S2** | Brazo B: la media de las 20 mejores tiene menos riesgo que quedarse con la mejor |

Prueba exacta del signo, de una cola, con el conjunto como unidad. Holm sobre las dos, $\alpha=0{,}05$. **Se confirma** solo si $p_{\mathrm{Holm}}<0{,}05$ **y** la diferencia mediana llega a 0,05 márgenes a favor, el mismo listón del estudio 1.

## Secundarios, sin decisión

Prevalencia del *overtuning*, $k\in\{5,10,50\}$, media de todas, Caruana básico y mejorado, y la media de 20 con retención frente a la ganadora de la validación cruzada.

## Compromisos

- Todo lo que se decidió ($k=20$, umbral, rivales) viene del estudio 1. El ensayo con cuatro conjuntos del piloto (`results/f5_ensayo.json`) solo sirvió para comprobar que el código funciona y medir el tiempo.
- Se informa de las dos hipótesis, salgan como salgan. Si S1 falla, se dice en el resumen del artículo.
- Una sola ejecución, con este código.
