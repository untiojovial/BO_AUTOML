# Fase 4: resultados confirmatorios

Fecha: 25-12-2026. Protocolo congelado en `4f5b605` ([`PROTOCOL_EXPERIMENTS.md`](PROTOCOL_EXPERIMENTS.md)); los datos reservados se descargaron después y el análisis se ejecutó una vez, sin cambios (`53b9431`).

**Dictamen: H2, la hipótesis principal, se confirma. En total se confirman tres de siete.** Las otras cuatro son significativas pero no alcanzan el tamaño mínimo fijado (0,05 márgenes), y se informan como no confirmadas.

## Hipótesis

Medidas en el test exterior con 44<!--@f4_confirmacion:analisis/azar_100_test/n--> conjuntos. Efecto: diferencia mediana en márgenes; negativo favorece a la media de 20.

| | Enunciado | Efecto | $p$ de Holm | ¿Se confirma? |
|---|---|---|---|---|
| H1 | Más del 10 % de los conjuntos tiene *overtuning* de al menos 0,10 | — | $2\cdot10^{-5}$ | **Sí** |
| **H2** (principal) | La media de 20 gana a la mejor parada fija | −0,105<!--@f4_confirmacion:hipotesis/H2/efecto_mediano--> | $5\cdot10^{-7}$ | **Sí** |
| H3 | La media de 20 tiene menos *overtuning* | −0,030<!--@f4_confirmacion:hipotesis/H3/efecto_mediano--> | $3\cdot10^{-3}$ | No |
| H4 | Gana a las tres versiones de GUARD | −0,048<!--@f4_confirmacion:hipotesis/H4/efecto_mediano--> | $3\cdot10^{-3}$ | No |
| H5 | Gana a Caruana con 50 pasos | −0,087<!--@f4_confirmacion:hipotesis/H5/efecto_mediano--> | $1\cdot10^{-2}$ | **Sí** |
| H6 | Como H2, con búsqueda bayesiana | −0,046<!--@f4_confirmacion:hipotesis/H6/efecto_mediano--> | $3\cdot10^{-3}$ | No |
| H7 | Gana a la mejor única con toda la validación | −0,026<!--@f4_confirmacion:hipotesis/H7/efecto_mediano--> | $2\cdot10^{-2}$ | No |

- **H2:** la media de 20 gana en 39<!--@f4_confirmacion:analisis/azar_100_test/k20_frente_a/parada_ideal/gana--> de 44<!--@f4_confirmacion:analisis/azar_100_test/k20_frente_a/parada_ideal/n--> conjuntos. La reducción mediana de la pérdida es del 2,1<!--@f4_extra:azar_100_test/pct_frente_a_ideal*-1--> % frente a la mejor parada fija y del 3,4<!--@f4_extra:azar_100_test/pct_frente_a_una*-1--> % frente a no parar.
- **H7:** es el caso corriente, con toda la validación. La media simple mejora solo un 0,3<!--@f4_extra:azar_toda_test/pct_frente_a_una*-1--> %; Caruana, un 1,8<!--@f4_extra:azar_toda_test/pct_caruana_frente_a_una*-1--> % (exploratorio).

**Excluidos por archivo truncado en origen** (regla fijada antes): `ozone-level-8hr`, `pol`, `OnlineNewsPopularity`, `madelon`, `Brazilian_houses` y `satimage`.

## Repetición de E1

La explicación por familias vuelve a fallar, ahora por poco: correlación parcial 0,36<!--@f4_replica_e1:dictamen/parcial/valor-->, intervalo [−0,01<!--@f4_replica_e1:dictamen/parcial/ic95/0-->; 0,64<!--@f4_replica_e1:dictamen/parcial/ic95/1-->]. Con los 40 de desarrollo era −0,04<!--@e1_fuego:dictamen/parcial/valor-->. Los intervalos se solapan mucho: no está resuelto que las familias no importen.

## Comprobaciones posteriores (exploratorias)

Salieron de la revisión adversarial ([`REVIEWER_2_AUDIT.md`](../paper/REVIEWER_2_AUDIT.md)) y cambian cómo hay que leer los resultados.

| Pregunta | Respuesta |
|---|---|
| ¿Infla el ruido el *overtuning* de H1? | Algo. Con un cálculo exacto y 400 particiones quedan 15<!--@f4_ot_exacto:resumen/100_test/directo/prevalencia--> conjuntos en vez de 16<!--@f4_confirmacion:analisis/azar_100_test/ot_una/prevalencia-->, y la mediana baja de 0,084<!--@f4_confirmacion:analisis/azar_100_test/ot_una/mediana--> a 0,034<!--@f4_ot_exacto:resumen/100_test/directo/mediana-->. H1 se sostiene |
| ¿Es real el efecto pequeño de H3? | Probablemente no. Al cruzar mitades, la media tiene menos *overtuning* en 21<!--@f4_robustez:resumen/100/ot_k20_menos_una_cruzado/gana--> de 44 |
| ¿Es «ideal» la parada ideal? | **Solo entre las paradas fijas.** Un oráculo que elige el mejor momento de cada ejecución mirando el test gana a la media de 20, que vence en 4<!--@f4_robustez:resumen/100/k20_menos_ideal_por_repeticion/gana--> de 44 |
| ¿Aguanta H5 ante un Caruana mejorado? | **No.** Con biblioteca recortada, inicio ordenado y bolsas empatan: −0,008<!--@f4_robustez:resumen/100/k20_menos_caruana_mejorado/mediana-->, 23<!--@f4_robustez:resumen/100/k20_menos_caruana_mejorado/gana--> de 44 |
| ¿Y si los excluidos fueran derrotas? | H2 aguanta. H5 no ($p$ = 0,06<!--@f4_robustez:resumen/excluidos_como_derrota/caruana_50/p-->) |
| ¿Explica el teorema 3 cuántas conviene promediar? | Ordena bien los conjuntos (correlación entre 0,63<!--@f4_robustez:resumen/toda/spearman_k/0--> y 0,81<!--@f4_robustez:resumen/400/spearman_k/0-->), pero se queda corto en el nivel. Usa datos del test: explica, no sirve como regla |

## Reproducir

```bash
export TABREPO=/ruta/a/tabrepo_data
.venv/bin/python experiments/f4_descarga.py confirmacion
.venv/bin/python experiments/f4_confirmatorio.py confirmacion   # unos 5 minutos con 4 núcleos
.venv/bin/python experiments/f4_replica_e1.py
.venv/bin/python experiments/f4_robustez.py && .venv/bin/python experiments/f4_ot_exacto.py && .venv/bin/python experiments/f4_extra.py
```
