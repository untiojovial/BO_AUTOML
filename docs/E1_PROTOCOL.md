# Protocolo de la prueba de fuego E1

Fecha: 24-12-2026. Escrito y publicado **antes de descargar ninguna predicción** de TabRepo. Los SHA-256 de este texto, del código y de la lista de conjuntos están en `docs/E1_PROTOCOL.sha256`.

## Pregunta

¿La diferencia de ruido o de correlación entre familias de modelos predice en qué conjuntos de datos aparece *overtuning*, es decir, dónde seguir buscando empeora el modelo elegido?

## Qué se había visto antes de escribir esto

- De TabRepo: nombres de conjuntos y modelos, formas de las matrices y tamaños de archivo. **Ninguna predicción, etiqueta ni error.**
- El código se depuró solo con datos simulados (`tests/`).
- El autor ya usó en `BO-ANTIPINSKER` las tablas de error agregado de TabRepo. No son datos nuevos para él. Las predicciones por fila no se usaron allí.
- Por la literatura se sabe que TabArena observa que algunas redes neuronales se eligen de más.

## Datos

- TabRepo `2023_11_14`, revisión `0889d0ce…`, pliegue exterior 0, predicciones fuera de pliegue. Se excluyen `FTTransformer` y `TabPFN`, que tienen 7 y 3 configuraciones. Quedan unas 1.500 configuraciones de 8 o 9 familias.
- Aptos: al menos 1.000 filas, archivo de hasta 250 MB y al menos 8 familias. De cada serie de conjuntos casi iguales se conserva uno. Quedan 91.
- Orden por SHA-256 del nombre: los 40 primeros son para esta prueba (`desarrollo`) y los 50 siguientes quedan **reservados para la Fase 4** y no se descargan ahora.
- Si hay más de 8.000 filas se toman 8.000 al azar, con semilla fija.

## Medida

- **Pérdida principal:** logarítmica en clasificación (recortada en $1{,}19\cdot10^{-7}$) y cuadrática partida por la varianza en regresión. Secundaria: error 0–1.
- Las filas se parten en dos mitades, A y B.
- **Observado, solo con B:** se eligen $m$ filas para validar y el resto mide el riesgo, 400 veces. Se sortean $T$ configuraciones (familia a partes iguales y luego configuración) y gana la de menor error de validación. La media sobre el sorteo es exacta. $T$ va de 1 a 1.000.
- **Overtuning relativo:** $\mathrm{OT}=\dfrac{R(1000)-\min_T R(T)}{\text{riesgo mediano}-\text{cuantil }1\,\%}$. La escala es la distancia entre una configuración típica y las mejores. Secundaria: la definición 3.2 de Schneider et al., que divide por $R(1)-\min_T R(T)$.
- **Predicción, solo con A:** el mismo OT en un modelo gaussiano donde el ruido depende **solo de la familia**: una varianza propia por familia y una covarianza entre medias de familia.
- **Referencia sin familias:** cociente entre el ruido típico de la validación y la misma escala, con A.
- **Tamaño principal:** $m=100$. Secundarios: 50 y 200.

## Criterio de éxito

E1 se da por apoyada **solo si se cumplen los tres**, con la pérdida principal y $m=100$:

| | Criterio | Umbral |
|---|---|---|
| **C1** | El fenómeno existe: proporción de conjuntos con $\mathrm{OT}\ge0{,}10$ | $\ge 10\,\%$ |
| **C2** | Se predice: correlación de Spearman entre OT predicho con A y observado con B | $\ge0{,}4$ y extremo inferior del IC95 $>0$ |
| **C3** | Es por las familias y no solo por el ruido total: la misma correlación, parcial respecto a la referencia sin familias | extremo inferior del IC95 $>0$ |

Intervalos: *bootstrap* percentil sobre conjuntos, 4.000 réplicas.

**Controles, sin umbral.** Con ruido homogéneo el OT predicho debe ser casi cero (K3). Barajar las etiquetas de familia debe empeorar la predicción. El «techo» es predecir B repitiendo en A el mismo procedimiento.

## Qué pasa después

- **Si E1 se cumple:** la hipótesis pasa a la Fase 4 y se contrasta con los 50 conjuntos reservados.
- **Si falla cualquiera de los tres:** se escribe así en `PHASE1_DISCOVERY.md` y no se cambian ni la medida ni los umbrales. El autor ha pedido completar todas las fases, de modo que seguirían, pero el manuscrito diría que la explicación por familias no se sostuvo.
- Todo análisis no descrito aquí se marcará como exploratorio.
