# Fase 1: qué se ha encontrado

Fecha: 25-12-2026. Las cifras salen de `results/` y las comprueba `paper/check_numbers.py`. Salvo E1, todo lo de esta página es **exploratorio**: se decidió viendo los datos de desarrollo y no prueba nada por sí solo.

## Resumen

1. **E1 falla.** La diferencia de ruido entre familias no explica en qué conjuntos aparece el *overtuning* mejor que el ruido total.
2. **El problema es real y frecuente** con 100 filas de validación, también con búsqueda bayesiana.
3. **Con poca validación, promediar las mejores ayuda más que parar antes**, incluso si se conociera el momento ideal de parar. Es el hallazgo que pasa a la Fase 4. Con mucha validación, la ventaja casi desaparece.
4. **`GUARD-AUTOML` no se sostiene** en ninguna de las tres versiones probadas.

## E1: prueba con el criterio fijado de antemano

Protocolo publicado en `367badd`, antes de descargar las predicciones. 40 conjuntos, $m=100$.

| Criterio | Umbral | Resultado | |
|---|---|---|---|
| C1. Conjuntos con $\mathrm{OT}\ge0{,}10$ | ≥ 10 % | 62,5<!--@e1_fuego:dictamen/prevalencia*100--> % | Se cumple |
| C2. Correlación entre lo predicho por familias y lo observado | ≥ 0,4 e IC95 > 0 | 0,44<!--@e1_fuego:dictamen/spearman_completo/valor--> [0,14<!--@e1_fuego:dictamen/spearman_completo/ic95/0-->; 0,67<!--@e1_fuego:dictamen/spearman_completo/ic95/1-->] | Se cumple |
| **C3. La misma, descontando el ruido total** | IC95 > 0 | **−0,04<!--@e1_fuego:dictamen/parcial/valor-->** [−0,45<!--@e1_fuego:dictamen/parcial/ic95/0-->; 0,36<!--@e1_fuego:dictamen/parcial/ic95/1-->] | **Falla** |

**Veredicto: no se sostiene.** Un simple cociente entre ruido y diferencias de calidad, que ignora las familias, predice mejor: 0,72<!--@e1_fuego:dictamen/spearman_ruido_senal/valor-->.

- **Controles.** Con ruido homogéneo el OT predicho es casi cero (máximo 0,0001<!--@e1_fuego:dictamen/homogeneo_max-->), como exige K3. Repetir el procedimiento con otras filas predice muy bien, 0,96<!--@e1_fuego:dictamen/spearman_techo/valor-->: el fenómeno es estable, lo que falla es la explicación.
- **Dos archivos truncados en origen.** `volcanoes-a3` y `wilt` tienen a cero las predicciones del 81 % y el 36 % de las configuraciones en el archivo publicado (su huella coincide con la de Hugging Face). El veredicto principal los incluye, como decía el protocolo. Sin ellos falla también C2: 0,39<!--@e1_sensibilidad:principal_m100/spearman_completo/valor-->.
- **Otros tamaños y error 0–1:** C3 falla en todos los casos.

**Por qué falla el modelo.** Con las mismas covarianzas, un ruido gaussiano predice un OT mediano de 0,61<!--@f1_mecanismo:resumen/principal/gauss_compartido/mediana--> y el ruido real da 0,28<!--@f1_mecanismo:resumen/principal/real_compartido/mediana-->. La forma del ruido importa, no solo su varianza.

## 1A. Búsqueda adaptativa frente a azar

Procesos gaussianos con espectro $k^{-\alpha}$; GP-EI con el núcleo verdadero. Cociente entre el optimismo de GP-EI y el del azar, con señal:

| $\alpha$ | 0 | 1 | 1,5 | 2 | 3 |
|---|---|---|---|---|---|
| $T=16$ | 1,23<!--@f1_adaptativo:celdas/5/cociente_T16--> | 1,45<!--@f1_adaptativo:celdas/6/cociente_T16--> | 1,40<!--@f1_adaptativo:celdas/7/cociente_T16--> | 1,30<!--@f1_adaptativo:celdas/8/cociente_T16--> | 1,13<!--@f1_adaptativo:celdas/9/cociente_T16--> |
| $T=64$ | 1,15<!--@f1_adaptativo:celdas/5/cociente_T64--> | 1,27<!--@f1_adaptativo:celdas/6/cociente_T64--> | 1,22<!--@f1_adaptativo:celdas/7/cociente_T64--> | 1,13<!--@f1_adaptativo:celdas/8/cociente_T64--> | 1,02<!--@f1_adaptativo:celdas/9/cociente_T64--> |

La adaptatividad añade como mucho un 45 %. Es máxima con espectros intermedios y desaparece en los dos extremos: sin correlación no hay nada que explotar, y con mucha se agotan pronto las opciones. Con ruido puro y $\alpha=0$ el cociente es 0,99<!--@f1_adaptativo:celdas/0/cociente_T16-->, como predice K2.

## 1B. ¿Hay un $T^*$ interior con búsqueda real?

Reserva de TabRepo con sus hiperparámetros, $m=100$, hasta 200 pruebas.

| | OT mediano | Conjuntos con OT ≥ 0,10 |
|---|---|---|
| Azar | 0,13<!--@f1_busqueda:resumen/azar/ot_mediana--> | 58<!--@f1_busqueda:resumen/azar/prevalencia*100--> % |
| TPE | 0,09<!--@f1_busqueda:resumen/tpe/ot_mediana--> | 47<!--@f1_busqueda:resumen/tpe/prevalencia*100--> % |
| GP-EI | 0,11<!--@f1_busqueda:resumen/gp_ei/ot_mediana--> | 53<!--@f1_busqueda:resumen/gp_ei/prevalencia*100--> % |

Sí, en cerca de la mitad de los conjuntos. No es peor con búsqueda bayesiana, igual que ven Schneider et al.

## 1C. Ensamblar

Diferencia mediana de riesgo con quedarse con la mejor tras 1.000 pruebas, en unidades del margen (distancia entre una configuración típica y las mejores). Negativo es mejor.

| | $m=100$ | $m=400$ |
|---|---|---|
| Caruana, 50 pasos | −0,26<!--@f1_elegir:resumen/100/caruana_50/mediana--> | −0,18<!--@f1_elegir:resumen/400/caruana_50/mediana--> |
| *Stacking* convexo | −0,46<!--@f1_elegir:resumen/100/stacking/mediana--> | −0,20<!--@f1_elegir:resumen/400/stacking/mediana--> |
| **Media de las 10 mejores** | **−0,55<!--@f1_elegir:resumen/100/media_10_mejores/mediana-->** | −0,17<!--@f1_elegir:resumen/400/media_10_mejores/mediana--> |

- **No hay un $M^*$ de Caruana que importe:** a partir de unos 8 pasos la curva es plana.
- **Con poca validación, los pesos sobran.** La media simple gana a los métodos que ajustan pesos. Con 400 filas la ventaja desaparece.
- **Calibración:** sin diferencias apreciables (error de calibración mediano entre 0,016 y 0,017).

## Promediar frente a parar

Media de las $k$ mejores tras 1.000 pruebas, frente a **una sola con el mejor momento de parada elegido a posteriori**, algo que nadie puede hacer en la práctica:

| | $k=5$ | $k=10$ | $k=20$ | $k=50$ |
|---|---|---|---|---|
| Diferencia mediana, $m=100$ | −0,15<!--@f1_promedio:resumen/100/frente_a_mejor_T/5--> | −0,24<!--@f1_promedio:resumen/100/frente_a_mejor_T/10--> | −0,29<!--@f1_promedio:resumen/100/frente_a_mejor_T/20--> | −0,33<!--@f1_promedio:resumen/100/frente_a_mejor_T/50--> |
| Conjuntos en que gana | 87<!--@f1_promedio:resumen/100/gana_a_mejor_T/5*100--> % | 92<!--@f1_promedio:resumen/100/gana_a_mejor_T/10*100--> % | 92<!--@f1_promedio:resumen/100/gana_a_mejor_T/20*100--> % | 95<!--@f1_promedio:resumen/100/gana_a_mejor_T/50*100--> % |

### Corrección: la ventaja estaba inflada

Las tablas 1B, 1C, 1E y la anterior miden el riesgo en filas **fuera de pliegue**, donde a cada fila la predice un solo modelo. En el test de TabRepo cada configuración ya es la media de una bolsa de modelos, y promediar encima aporta menos. Las mismas selecciones, medidas en los dos sitios ($k=20$ frente a la parada ideal):

| Filas para elegir | Fuera de pliegue | **Test exterior** | Gana en test |
|---|---|---|---|
| 100 | −0,31<!--@f1_test_exterior:resumen/100/fuera_de_pliegue/k20_menos_ideal/mediana--> | **−0,11<!--@f1_test_exterior:resumen/100/test/k20_menos_ideal/mediana-->** | 32<!--@f1_test_exterior:resumen/100/test/k20_menos_ideal/gana--> de 37<!--@f1_test_exterior:resumen/100/test/n--> |
| 400 | −0,18<!--@f1_test_exterior:resumen/400/fuera_de_pliegue/k20_menos_ideal/mediana--> | **−0,04<!--@f1_test_exterior:resumen/400/test/k20_menos_ideal/mediana-->** | 29<!--@f1_test_exterior:resumen/400/test/k20_menos_ideal/gana--> de 37<!--@f1_test_exterior:resumen/400/test/n--> |
| 1600 | −0,12<!--@f1_test_exterior:resumen/1600/fuera_de_pliegue/k20_menos_ideal/mediana--> | **−0,02<!--@f1_test_exterior:resumen/1600/test/k20_menos_ideal/mediana-->** | 20<!--@f1_test_exterior:resumen/1600/test/k20_menos_ideal/gana--> de 28<!--@f1_test_exterior:resumen/1600/test/n--> |

El efecto con 100 filas sigue siendo claro, pero es un tercio de lo que parecía. Con 1.600 es casi nulo. La Fase 4 usa el test como medida principal. (`topo_2_1` se retira: su archivo de test está truncado en origen.)

### *Overtuning* al promediar

Fuera de pliegue, el OT mediano pasa de 0,27<!--@f1_promedio:resumen/100/ot_mediana/1--> con una sola a 0,00<!--@f1_promedio:resumen/100/ot_mediana/20--> con 20.

## 1D. Partición

18 conjuntos de OpenML, 500 filas para elegir y reentrenar, 32 configuraciones. Arrepentimiento mediano, en unidades del margen:

| 10 % | 20 % | 33 % | 50 % | $K=2$ | $K=5$ | $K=10$ |
|---|---|---|---|---|---|---|
| 0,36<!--@f1_particion:resumen/retencion_0.1/arrepentimiento_mediano--> | 0,23<!--@f1_particion:resumen/retencion_0.2/arrepentimiento_mediano--> | 0,20<!--@f1_particion:resumen/retencion_0.33/arrepentimiento_mediano--> | 0,10<!--@f1_particion:resumen/retencion_0.5/arrepentimiento_mediano--> | 0,11<!--@f1_particion:resumen/K_2/arrepentimiento_mediano--> | 0,07<!--@f1_particion:resumen/K_5/arrepentimiento_mediano--> | 0,07<!--@f1_particion:resumen/K_10/arrepentimiento_mediano--> |

La validación cruzada gana siempre a retener un trozo, y pasar de 5 a 10 particiones no aporta nada (K10).

## 1E. `GUARD-AUTOML`

| Regla que solo ve la validación, $m=100$ | Diferencia mediana con no parar |
|---|---|
| Parar donde lo indica la complejidad de Rademacher de los residuos | −0,06<!--@f1_elegir:resumen/100/guard_rademacher/mediana--> |
| Parar donde lo indica un remuestreo *bootstrap* | −0,07<!--@f1_elegir:resumen/100/guard_bootstrap/mediana--> |
| Penalizar por el error típico de cada configuración | −0,08<!--@f1_elegir:resumen/100/penaliza_error_tipico/mediana--> |
| *Thresholdout* | +0,17<!--@f1_elegir:resumen/100/thresholdout/mediana--> |
| **Media de las 10 mejores, sin detector** | **−0,55<!--@f1_elegir:resumen/100/media_10_mejores/mediana-->** |

Con $m=400$, la versión de Rademacher empeora: +0,08<!--@f1_elegir:resumen/400/guard_rademacher/mediana-->. También probé una versión que elige cuántas promediar corrigiendo el optimismo, y pierde frente a un número fijo de 20 o 50.

## Puerta

- **La hipótesis original y la de las familias: NO-GO.** No se vuelve a ellas.
- **GO, con otro centro: «promediar, no parar».** Las hipótesis se fijan en [`PROTOCOL_EXPERIMENTS.md`](PROTOCOL_EXPERIMENTS.md) y se contrastan con conjuntos que siguen sin abrirse.
- **Novedad, sin exagerar.** Que promediar estabiliza la selección se sabe desde hace décadas. Lacoste et al. (2014) y Lévesque et al. (2016) ya muestran que mezclar configuraciones gana a elegir una sola, y Cawley y Talbot (2010) lo mencionan como remedio. Lo que no he encontrado es la comparación con la parada ideal ni la medida de cuánto desaparece el *overtuning*.
