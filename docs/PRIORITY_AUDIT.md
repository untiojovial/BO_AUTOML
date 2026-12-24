# Auditoría de prioridad (Fase 0)

Fecha: 24-12-2026. Especificación auditada: `AUTOML_OVERFIT_PROMPT.pdf`, SHA-256 `9e34e3d7…de3979`. No es una revisión sistemática.

## Dictamen

**Cerrada: GO condicionado a reformular la tesis.** La especificación no puede pasar a la Fase 1 tal como está escrita.

- **Ya publicado o elemental:** 1A.1, 1A.2 (en `BO_IDEA_CLAUDE`), 2B.2, 3A y 3B para candidatas fijas.
- **Falso como regla general:** 1B, la «ley» de $M^*$ y el techo con $Q$. Contraejemplos en `ERRATA_AND_KILLS.md`.
- **Hueco que sí parece libre:** cuándo, exactamente, buscar más empeora el modelo elegido. La respuesta apunta a la **heterogeneidad entre familias**, no al número de evaluaciones. La propuesta está en §4.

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
| **Ng**, ICML 1997 | Buscar más puede empeorar el resultado; usa la ley a posteriori del error verdadero dado el de validación. Propone LOOCVCV para elegir cuántas candidatas mirar. **Puede contener K3** | **No.** Solo a través de *Overtuning* |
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
| Juditsky y Nemirovski, 2000, [doi](https://doi.org/10.1214/aos/1015951994) | `[CONOCIDO]` Agregación convexa | A través del anterior |
| Caruana et al., ICML 2004, [doi](https://doi.org/10.1145/1015330.1015432), e ICDM 2006, [doi](https://doi.org/10.1109/icdm.2006.76) | El algoritmo | Metadatos; lo describe Purucker y Beel |
| **Purucker y Beel**, 2023, [2307.00286](https://arxiv.org/abs/2307.00286) | Cuándo sobreajustan los pesos según la métrica; dispersión y pesos discretos | §4 y fragmentos |
| **TabArena**, [2506.16791](https://arxiv.org/abs/2506.16791) | Ap. A.6: ModernNCA y RealMLP se eligen de más por sobreajuste. ModernNCA empeora a partir de 25 configuraciones. **Piden un método para corregirlo** | Ap. A.6 |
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
| 1B, curva en U y $T^*$ | **Reformular: es el centro del artículo** | Falso en general (K3), cierto con familias distintas (K4) |
| 2A, Caruana | **Reformular** | No es Frank–Wolfe ni hay un $M^*$ universal (K6). La parte minimax es de Dai, Rigollet y Zhang |
| 2B.1, techo | **Observación** | Elemental con correlaciones, falso con $Q$ (K7) |
| 2B.2, calibración | **Observación** | Ranjan y Gneiting; el enunciado general es falso (K8) |
| 3A, partición | **Observación** | Cálculo elemental. Lo aprovechable: el 80/20 pierde como mucho $\sqrt5$ (K9) |
| 3B, $K$ particiones | **Solo la parte adaptativa** | El resto está en Nagler et al. (K10) |
| 4, `GUARD-AUTOML` | **Reformular** | No puede localizar $T^*$ solo con los residuos (K11) |
| 5, Lean y Arb | **Viable** | Formalizar lo reformulado, no lo falso |

## 3. Por qué cambia el centro

La especificación pregunta cuántas iteraciones hacen falta para sobreajustar. K3 y K4 indican que esa no es la variable decisiva:

- **Si todas las candidatas tienen el mismo tipo de error**, buscar más nunca empeora el modelo elegido, por grande que sea $T$.
- **Si unas familias tienen más ruido que otras**, o están menos correlacionadas entre sí, la búsqueda acaba prefiriendo las ruidosas, y entonces sí empeora.

Esto explicaría a la vez dos observaciones publicadas sin teoría: que la mayoría de las búsquedas no sufran *overtuning* y que TabArena elija de más las redes neuronales. `[CONJ]`

## 4. Reformulación propuesta para la Fase 1

| | Enunciado | Estado | Precedente que hay que citar |
|---|---|---|---|
| **R1** | Con candidatas i.i.d. y $h(x)=\mathbb E[L\mid\hat L=x]$, la curva $T\mapsto\mathbb E L(\hat\theta_T)$ tiene como mucho tantos cambios de monotonía como $h$. Corolarios: sin *overtuning* si $h$ es monótona; $T^*$ único con dos familias gaussianas de varianza distinta | `[DEM]` si $h$ es monótona (K3). El resto `[CONJ]`: el núcleo $T(1-u)^{T-1}$ es totalmente positivo y bastaría el teorema de Karlin | Ng; Kwa et al.; Karlin |
| **R2** | Ley explícita de la sobrerrepresentación de la familia ruidosa, para el ganador único y para Caruana | `[CONJ]` | Emelianov et al.; TabArena A.6 |
| **R3** | Extender el límite de Nagler et al. a búsqueda adaptativa y a $T$ creciente. De ahí, la saturación en $K$ para BO | `[CONJ]` | Nagler et al.; Bayle et al. |
| **R4** | Frontera exacta entre Caruana y ganador único, según la distancia entre modelos ($n\tau^2$), para $T$ modelos | `[DEM]` con $T=2$ (K6). El resto `[CONJ]` | Dai, Rigollet y Zhang |
| **R5** | `GUARD-AUTOML` como **corrección por familia** de la validación, con la garantía de no empeorar cuando no hay heterogeneidad. La parada es un caso particular | `[CONJ]` | Makarova et al.; Farzaneh y Simeone |

**Título provisional alternativo:** *When Does More AutoML Hurt? Heterogeneous Validation Noise, Overtuning, and Greedy Ensembles*.

**Prueba de fuego para la Fase 1.** Con datos reales hay que comprobar que (i) las familias difieren en ruido o correlación y (ii) esa diferencia predice en qué conjuntos aparece *overtuning*. Si (ii) falla, la tesis se queda en teoría sin fenómeno, y el dictamen debe ser No-Go.

**Riesgos.** R1 es corto; el peso del artículo tiene que venir de R2–R4. Ng (1997) podría contener parte de R1. *Annals of Statistics* parece poco realista; *JMLR* encaja mejor.

## 5. Datos y entorno

- **TabRepo** guarda predicciones de validación y prueba por configuración, que es lo que R2, R4 y R5 necesitan. Son rejillas y búsqueda aleatoria, no trayectorias de BO: el pilotaje de BO habrá que ejecutarlo.
- **TabRepo ya se usó** en `BO-ANTIPINSKER` y en *Overtuning*. La fase confirmatoria no puede presentarlo como datos no vistos. Véase `REUSE_AND_OVERLAP.md`, §4.
- **OpenML no está** entre los hosts permitidos de este entorno. Hay que autorizarlo o usar copias en Hugging Face, S3 o PMLB.

## 6. Alcance de la búsqueda y pendientes

Fuentes: API de arXiv, OpenAlex (por título y resumen) y web general. No haber encontrado un precedente no demuestra que no exista. No busqué R1–R4 en zbMATH ni en MathSciNet.

Pendiente antes de afirmar prioridad por escrito:

1. **Leer Ng (1997) completo.** Es lo que más puede afectar a R1. `andrewng.org` y `ai.stanford.edu` están bloqueados en este entorno.
2. Buscar en estadística y economía la curva $T\mapsto\mathbb E L(\hat\theta_T)$ con error heterocedástico (*selection index*, *ranking and selection*, *implicit variance*).
3. Karlin (1968), para el enunciado exacto de la disminución de variación.
4. Guyon (1997) y Lévesque (2018), citados por otros y no localizados.
