# Auditoría de prioridad (Fase 0)

Fecha: 24-12-2026. Especificación auditada: `AUTOML_OVERFIT_PROMPT.pdf`, SHA-256 `9e34e3d7…de3979`. No es una revisión sistemática.

## Dictamen

**NO-GO para la tesis de la especificación, y también para el centro que propuse en la primera versión de este documento (commit `8dca318`).** Queda abierta una vía más estrecha, descrita en §4, condicionada a un pilotaje barato.

- **Ya publicado o elemental:** 1A.1, 1A.2 (en `BO_IDEA_CLAUDE`), 2B.2, 3A y 3B para candidatas fijas.
- **Falso como regla general:** 1B, la «ley» de $M^*$ y el techo con $Q$. Contraejemplos en `ERRATA_AND_KILLS.md`.
- **Mi reformulación de 1B también está publicada.** Cuándo empeora el elegido al buscar más, y cuántas veces puede girar la curva, lo resuelven Gui et al. (octubre de 2026) y Misra et al. (22-12-2026) para el «mejor de $N$» en modelos de lenguaje. Es la misma matemática. La causa la explicó Ng en 1997.
- **Lo que no he encontrado publicado:** si la diferencia de ruido entre familias explica el *overtuning* en datos reales, y un límite para la búsqueda adaptativa (R3). La comparación entre ensamblado y ganador único (R4) tiene precedentes cercanos.

**Por qué no salió en la primera búsqueda.** Busqué con el vocabulario de selección de modelos. Gui et al. y Misra et al. hablan de *best-of-N* y *reward hacking*, y no citan ni AutoML ni a Ng.

Etiquetas: `[CONOCIDO]` publicado; `[DEM]` demostrado en este repositorio; `[CONJ]` sin demostrar.

La columna «Leído» dice qué se abrió de verdad. «Metadatos» significa que solo se comprobaron título, autores, revista y DOI.

## 1. Lo que ya está hecho

### Sobreajuste de la validación

| Referencia | Qué contiene | Qué deja libre | Leído |
|---|---|---|---|
| **Nagler, Schneider, Bischl y Feurer**, NeurIPS 2024, [2405.15393](https://arxiv.org/abs/2405.15393) | `[CONOCIDO]` Teo. 2.1: $\sqrt n(\hat\mu-\mu)\to N(0,\Sigma)$ con el kernel $K$ de la especificación. Tabla 1: la validación cruzada de $M$ particiones tiene la misma varianza límite para todo $M$. Teo. 2.2: cota de arrepentimiento con la correlación | Búsqueda adaptativa y número de candidatas creciente: lo declaran como limitación | §2 y limitaciones |
| **Mania et al.**, 2019, [1905.12580](https://arxiv.org/abs/1905.12580) | `[CONOCIDO]` Teo. 2 y Cor. 4: la similitud entre modelos reduce el sobreajuste, también con consultas adaptativas | Constantes; familias con ruido distinto | §§1–4 |
| **Schneider, Bischl y Feurer**, *Overtuning*, AutoML 2025, [2506.19540](https://arxiv.org/abs/2506.19540) | `[CONOCIDO]` Definen y miden el fenómeno de 1B. En torno al 60 % de las búsquedas no lo sufre y un 10 % lo sufre de forma grave | **Declaran no incluir resultados teóricos** | §§2–5 y ap. B |
| Blum y Hardt, *The Ladder*, [1502.04585](https://arxiv.org/abs/1502.04585) | `[CONOCIDO]` Cota inferior $\sqrt{\log k/n}$ y ataque adaptativo con sesgo $\sqrt{k/n}$ | — | Enunciados |
| Dwork et al., *Science* 2015, [doi](https://doi.org/10.1126/science.aaa9375); Bassily et al., STOC 2016, [1511.02513](https://arxiv.org/abs/1511.02513); Feldman y Steinke, [1706.05069](https://arxiv.org/abs/1706.05069) y [1712.07196](https://arxiv.org/abs/1712.07196) | `[CONOCIDO]` Análisis adaptativo de peor caso. *Thresholdout* | Estructura de los candidatos | Metadatos |
| Russo y Zou, *IEEE Trans. Inf. Theory* 66(1), [1511.05219](https://arxiv.org/abs/1511.05219) | `[CONOCIDO]` Sesgo $\le\sigma\sqrt{2I/n}$ | — | Fragmentos de las prop. 1–3 |
| Zrnic y Hardt, [1901.11143](https://arxiv.org/abs/1901.11143) | `[CONOCIDO]` Analistas «naturales», entre lo no adaptativo y el peor caso | BO en concreto | Resumen y enunciados |
| Feldman, Frostig y Hardt, [1905.10360](https://arxiv.org/abs/1905.10360) | `[CONOCIDO]` Con más clases se sobreajusta menos | — | Resumen |
| Bertran, Roth y Wu, 2026, [2606.11045](https://arxiv.org/abs/2606.11045) | `[CONOCIDO]` Explicación por longitud de descripción | — | Resumen y enunciados |
| Schröder, Baratchi y van Rijn, 2025, [doi](https://doi.org/10.1007/978-3-031-91398-3_14) | Separan el sobreajuste por selección del adaptativo, en 64 conjuntos | Teoría | Solo a través de *Overtuning* |

### Cuándo buscar más empeora

| Referencia | Qué contiene | Leído |
|---|---|---|
| **Gui et al.**, 10-2026, [2610.34375](https://arxiv.org/abs/2610.34375) | `[CONOCIDO]` **Teo. 3.2: la curva del mejor de $N$ no gira más veces que $h$.** Es R1, con la prueba por la regla de Descartes. §3.3: con ruido log-cóncavo independiente nunca baja (K3). Prop. 3.4: con ruido gaussiano de varianza distinta puede acabar por debajo del azar (K4) | §§1–3 |
| **Misra, Ananthakrishnan y Jagadeesan**, 22-12-2026, [2612.37479](https://arxiv.org/abs/2612.37479) | `[CONOCIDO]` Cota superior más fina, cota **inferior** y una corrección (agrupar puntuaciones) que elimina los giros sin perder en ningún $N$ | §§1–3; el resto, fragmentos |
| Alladin et al., 30-11-2026, [Zenodo](https://zenodo.org/records/24693898) | La misma cota de giros para puntuaciones discretas | Resumen |
| Abdaljalil et al., 12-2026, [2612.10757](https://arxiv.org/abs/2612.10757) | `[CONOCIDO]` Fórmula exacta con puntuaciones discretas; monotonía si $h$ es monótona | §§1–5.1 |
| Khalaf et al., NeurIPS 2025, [2506.19248](https://arxiv.org/abs/2506.19248) | Aplican el teorema de Karlin al mejor de $n$. **Su teorema 1 es falso tal como está enunciado** (K13) | §2 y ap. B |
| **Ng**, ICML 1997, [web del autor](https://andrewng.org/publications/preventing-overfitting-of-cross-validation-data) | `[CONOCIDO]` El mismo $h$. §3.2: la causa son las **varianzas distintas** del error de validación. §4: $n_{opt}$. Teo. 1: elegir un percentil adecuado nunca es peor que elegir el mejor de $n$. LOOCVCV lo estima. Deja como **problema abierto** caracterizar cuándo ocurre | Completo |
| **Kwa, Thomas y Garriga-Alonso**, 2024, [2407.14503](https://arxiv.org/abs/2407.14503) | `[CONOCIDO]` Teo. 6: con error independiente de cola ligera, $E[V\mid X+V>t]\to\infty$. Con cola pesada, no. Experimento con el mejor de $N$ | §3.4 |
| Majka y El-Mhamdi, 2025, [2505.23445](https://arxiv.org/abs/2505.23445) | Lo mismo con dependencia | Resumen |
| Gao, Schulman y Hilton, ICML 2023, [2210.10760](https://arxiv.org/abs/2210.10760) | Leyes empíricas en U al optimizar una recompensa aproximada | Metadatos |
| **Emelianov et al.**, EC 2020, [2006.13699](https://arxiv.org/abs/2006.13699) | `[CONOCIDO]` Al elegir a los mejores, el grupo con más ruido queda sobrerrepresentado. Es el mecanismo de TabArena A.6 en otro campo | Resumen y fragmentos |
| Smith y Winkler, 2006, [doi](https://doi.org/10.1287/mnsc.1050.0451) | La maldición del optimizador | Metadatos |

### Parada

| Referencia | Qué contiene | Leído |
|---|---|---|
| **Makarova et al.**, AutoML 2022, [2104.08166](https://arxiv.org/abs/2104.08166) | Para BO cuando el arrepentimiento cae por debajo del error estadístico de la validación cruzada. **Competidor obligatorio de `GUARD-AUTOML`** | Fragmentos |
| Wilson, NeurIPS 2024, [doi](https://doi.org/10.52202/079017-3118); Xie et al., [2507.12453](https://arxiv.org/abs/2507.12453); Wang et al., [2605.22561](https://arxiv.org/abs/2605.22561) | Otras reglas de parada de BO | Metadatos |
| Farzaneh y Simeone, *FnT Signal Processing* 20(4), 2026, [2606.25601](https://arxiv.org/abs/2606.25601) | Garantías con valores $e$ y parada en cualquier momento. Certifica el riesgo de lo elegido; no busca el punto de giro | Índice y fragmentos |

### Ensamblado

| Referencia | Qué contiene | Leído |
|---|---|---|
| **Dai, Rigollet y Zhang**, *Ann. Statist.* 2012, [1203.2507](https://arxiv.org/abs/1203.2507) | `[CONOCIDO]` Elegir un solo modelo es subóptimo ($\sqrt{\log M/n}$). Un algoritmo voraz penalizado alcanza el óptimo $\log M/n$ **desde el segundo paso** (teo. 4.2) | §§1, 2 y teo. 4.2 |
| **Cui y Yang**, 11-2026, [2611.40981](https://arxiv.org/abs/2611.40981) | `[CONOCIDO]` Cuándo promediar mejora a seleccionar con modelos de mínimos cuadrados no anidados: tres regímenes. Cotas para una búsqueda secuencial que **reutiliza la misma validación** al buscar y al pesar. **Lo más cercano a R4** | Resumen e introducción |
| Peng y Yang, *J. Econometrics*, [doi](https://doi.org/10.1016/j.jeconom.2020.12.003); Xu y Zhang, 2025, [doi](https://doi.org/10.1017/s0266466624000355); Cui y Yang, 11-2026, [2611.29189](https://arxiv.org/abs/2611.29189) | `[CONOCIDO]` La misma comparación para modelos lineales anidados | Solo a través de los dos de Cui y Yang |
| Yuan y Yang, *JASA* 2005, [doi](https://doi.org/10.1198/016214505000000088); Smith y Wallis, 2009, [doi](https://doi.org/10.1111/j.1468-0084.2008.00541.x); Claeskens et al., 2016, [doi](https://doi.org/10.1016/j.ijforecast.2015.12.005) | Cuándo combinar; coste de estimar los pesos | Resumen (los dos primeros); metadatos |
| Juditsky y Nemirovski, 2000, [doi](https://doi.org/10.1214/aos/1015951994) | `[CONOCIDO]` Agregación convexa | A través del anterior |
| Caruana et al., ICML 2004, [doi](https://doi.org/10.1145/1015330.1015432), e ICDM 2006, [doi](https://doi.org/10.1109/icdm.2006.76) | El algoritmo | Metadatos; lo describe Purucker y Beel |
| **Purucker y Beel**, 2023, [2307.00286](https://arxiv.org/abs/2307.00286) | Cuándo sobreajustan los pesos según la métrica; dispersión y pesos discretos | §4 y fragmentos |
| **TabArena**, [2506.16791](https://arxiv.org/abs/2506.16791) | Ap. A.6: ModernNCA y RealMLP se eligen de más por sobreajuste. ModernNCA empeora a partir de 25 configuraciones. **Piden un método para corregirlo** | Ap. A.6 |
| **Lacoste et al.**, 2014, [1402.0796](https://arxiv.org/abs/1402.0796) | `[CONOCIDO]` Mezclar configuraciones durante la búsqueda gana a elegir una sola, en 22 conjuntos de regresión y 39 de clasificación. Añadido el 25-12-2026 | Resumen y fragmentos |
| **Lévesque, Gagné y Sabourin**, UAI 2016, [1605.06394](https://arxiv.org/abs/1605.06394) | `[CONOCIDO]` Dicen expresamente que quedarse con una sola configuración sobreajusta la validación y que elegir varias lo reduce. No comparan con la parada ideal ni miden el *overtuning*. Añadido el 25-12-2026 | Resumen y §§2, 4 (fragmentos) |
| **Purucker y Beel**, *Assembled-OpenML*, taller de AutoML 2022, [2307.00285](https://arxiv.org/abs/2307.00285) | `[CONOCIDO]` **Evidencia en contra:** si se incluyen conjuntos pequeños, todas las técnicas de ensamblado quedan de media por debajo de la mejor sola. Allí el ensamblado aprende con el 5 % de los datos de cada pliegue. No prueban la media de las mejores ni la parada. Añadido el 25-12-2026 | Análisis y tabla 2 |
| **Purucker et al.**, *Q(D)O-ES*, AutoML 2023, [2307.08364](https://arxiv.org/abs/2307.08364) | `[CONOCIDO]` El reto principal de ensamblar a posteriori es que lo aprendido en validación no se traslada al test. Añadido el 25-12-2026 | Análisis y conclusiones |
| Cornelis et al., *OmicsGBench*, 2026, [2605.15511](https://arxiv.org/abs/2605.15511) | Promedian las diez mejores en validación porque la validación es ruidosa. Mejora la mayoría de los modelos, casi siempre dentro de la variación entre pliegues | Ap. E |
| Auto-sklearn, NeurIPS 2015, y 2.0, [doi](https://doi.org/10.15488/15562); AutoGluon, [2003.06505](https://arxiv.org/abs/2003.06505) | Sistemas de referencia | Metadatos |

### Diversidad y calibración

| Referencia | Qué contiene | Leído |
|---|---|---|
| **Tanna et al.**, 2026, [2605.18696](https://arxiv.org/abs/2605.18696) | $\bar Q=0{,}961$ y peor pérdida logarítmica al apilar. Ap. D: la ganancia no supera la fracción de casos con etiquetas distintas | §§1–2, 5.3 y ap. D–E |
| **Theisen et al.**, NeurIPS 2023, [2305.12313](https://arxiv.org/abs/2305.12313) | `[CONOCIDO]` Cotas superior e inferior de la mejora con el cociente desacuerdo/error, para $K$ clases | Resumen y teo. 2 |
| Wood et al., *JMLR* 2023, [2301.03962](https://arxiv.org/abs/2301.03962); Breiman, 2001, [doi](https://doi.org/10.1023/a:1010933404324); Kuncheva y Whitaker, 2003, [doi](https://doi.org/10.1023/a:1022859003006) | Teoría de la diversidad; correlación y fuerza; estadístico $Q$ | Metadatos |
| **Ranjan y Gneiting**, *JRSS B* 2010, [doi](https://doi.org/10.1111/j.1467-9868.2009.00726.x); Gneiting y Ranjan, 2013, [1106.1638](https://arxiv.org/abs/1106.1638) | `[CONOCIDO]` Promediar pronósticos calibrados **no** conserva la calibración | Teo. 3.1 y 3.2 del segundo |
| Candès y Sur, 2020, [doi](https://doi.org/10.1214/18-aos1789) | Cuándo existe el estimador logístico: relevante para apilar con $T/n$ grande | Metadatos |

### Partición y validación cruzada

| Referencia | Qué contiene | Leído |
|---|---|---|
| Bayle et al., NeurIPS 2020, [2007.12671](https://arxiv.org/abs/2007.12671) | `[CONOCIDO]` Teorema central del límite para validación cruzada | Fragmentos |
| Kearns, 1997, [doi](https://doi.org/10.1162/neco.1997.9.5.1143); Amari et al., 1997, [doi](https://doi.org/10.1109/72.623200); Yang, 2007, [doi](https://doi.org/10.1214/009053607000000514); Shao, 1993, [doi](https://doi.org/10.1080/01621459.1993.10476299); Joseph, 2022, [doi](https://doi.org/10.1002/sam.11583) | `[CONOCIDO]` Partición óptima bajo distintos modelos | Metadatos |

## 2. Dictamen por candidato

| Candidato | Dictamen | Motivo |
|---|---|---|
| 1A.1, saturación con $\alpha>1$ | **Fuera** | Falso como implicación (K1). Con $\gamma_2<\infty$ es Fernique–Talagrand |
| 1A.2, factor adaptativo | **Fuera como resultado nuevo** | Vale 1 en el bloque equicorrelacionado (K2). El caso general es de `BO_IDEA_CLAUDE` |
| 1B, curva en U y $T^*$ | **Fuera como resultado nuevo** | Falso en general (K3). La versión correcta es de Gui et al. y Misra et al. (K12) |
| 2A, Caruana | **Reformular** | No es Frank–Wolfe ni hay un $M^*$ universal (K6). La parte minimax es de Dai, Rigollet y Zhang |
| 2B.1, techo | **Observación** | Elemental con correlaciones, falso con $Q$ (K7) |
| 2B.2, calibración | **Observación** | Ranjan y Gneiting; el enunciado general es falso (K8) |
| 3A, partición | **Observación** | Cálculo elemental. Lo aprovechable: el 80/20 pierde como mucho $\sqrt5$ (K9) |
| 3B, $K$ particiones | **Solo la parte adaptativa** | El resto está en Nagler et al. (K10) |
| 4, `GUARD-AUTOML` | **Secundario** | No puede localizar $T^*$ solo con los residuos (K11). Compite con LOOCVCV (Ng), la agrupación de Misra et al. y el límite de presupuesto de Gui et al. |
| 5, Lean y Arb | **Viable** | Solo tiene sentido sobre R3 o R4 |

## 3. Qué se puede trasladar y qué no

Con el conjunto de validación $S$ fijo, la búsqueda **aleatoria** extrae candidatas i.i.d. Es justo la hipótesis de los teoremas del mejor de $N$, que se aplican sin cambios. Decirlo es útil, pero es una observación, no un teorema.

La hipótesis deja de cumplirse en dos casos habituales en AutoML, y ahí está el hueco:

- **La búsqueda se adapta** a los resultados anteriores: BO o *successive halving*.
- **No se elige un ganador**, sino que se promedian varios modelos: Caruana. Aquí el hueco es menor, por Cui y Yang.

Y no he encontrado respuesta a una pregunta empírica: si que unas familias tengan más ruido que otras explica por qué la mayoría de las búsquedas no sufren *overtuning* y por qué TabArena elige de más las redes neuronales. `[CONJ]`

## 4. Vía estrecha propuesta

| | Enunciado | Estado | Papel |
|---|---|---|---|
| **E1** | En datos reales, la diferencia de ruido o correlación entre familias predice en qué conjuntos aparece *overtuning* | `[CONJ]` | **Centro.** Es una pregunta empírica que usa la teoría publicada como herramienta |
| **R3** | Límite de Nagler et al. con búsqueda adaptativa y $T$ creciente; de ahí, la saturación en $K$ para BO | `[CONJ]` | El único resultado teórico sin precedente encontrado, y el más difícil |
| **R4** | Cuándo gana Caruana al ganador único, según la distancia entre modelos ($n\tau^2$), para $T$ predictores ya entrenados | `[DEM]` con $T=2$ (K6). El resto `[CONJ]` | Apoyo. Hay que separarlo de Cui y Yang |
| **R2** | Ley de la sobrerrepresentación de la familia ruidosa dentro del ensamblado de Caruana | `[CONJ]` | Apoyo. Con un solo ganador es casi inmediata (Emelianov et al.) |
| **R5** | Corrección por familia de la validación | `[CONJ]` | Solo si mejora a los métodos de la fila 4 de §2 |
| ~~R1~~ | Número de giros de la curva | `[CONOCIDO]` | Herramienta que se cita |

**Prueba de fuego, antes de cualquier teoría.** Con las predicciones guardadas de TabRepo se puede medir en qué conjuntos aparece *overtuning* y si lo predice la diferencia entre familias. El criterio de éxito se fija por escrito antes de mirar los datos. **Si E1 falla, recomiendo abandonar el proyecto.**

**Riesgos.** El campo se mueve muy deprisa: Gui et al. es del 25-10-2026 y Misra et al., del 22-12-2026. El título *When Does More AutoML Hurt?* ya no conviene, porque Alladin et al. usan *When Does More Sampling Hurt?*. Con E1 solo, el destino razonable es un congreso de AutoML o *TMLR*. *JMLR* exigiría además un teorema sólido en R3, y *Annals of Statistics* queda descartado.

## 5. Datos y entorno

- **TabRepo** guarda predicciones de validación y prueba por configuración, que es lo que R2, R4 y R5 necesitan. Son rejillas y búsqueda aleatoria, no trayectorias de BO: el pilotaje de BO habrá que ejecutarlo.
- **TabRepo ya se usó** en `BO-ANTIPINSKER` y en *Overtuning*. La fase confirmatoria no puede presentarlo como datos no vistos. Véase `REUSE_AND_OVERLAP.md`, §4.
- **OpenML no está** entre los hosts permitidos de este entorno. Hay que autorizarlo o usar copias en Hugging Face, S3 o PMLB.

## 6. Alcance de la búsqueda y pendientes

Fuentes: API de arXiv, OpenAlex (títulos, resúmenes y citas) y web general. No haber encontrado un precedente no demuestra que no exista, y esta auditoría ya falló una vez por eso. No busqué R2–R4 en zbMATH ni en MathSciNet.

Pendiente antes de afirmar prioridad por escrito:

1. Leer completos Cui y Yang (los dos) y Peng y Yang antes de escribir nada sobre R4.
2. Buscar en estadística y economía la curva $T\mapsto\mathbb E L(\hat\theta_T)$ con error heterocedástico (*selection index*, *ranking and selection*, *implicit variance*).
3. Karlin (1968), para el enunciado exacto de la disminución de variación.
4. Guyon (1997) y Lévesque (2018), citados por otros y no localizados.
