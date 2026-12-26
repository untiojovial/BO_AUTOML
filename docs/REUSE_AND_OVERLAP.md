# Qué viene de los repositorios previos y qué es propio (Fase 0)

Los cinco repositorios que cita la especificación, clonados aparte y **solo leídos**. No se ha copiado código ni se ha modificado ninguno.

## 1. Versiones consultadas

| Repositorio | Commit | Qué estudia de verdad |
|---|---|---|
| `BO_IDEA_CLAUDE` | `5b5bc42` | Cuánto se pierde al agrupar $k$ evaluaciones en $R$ rondas, con prior gaussiano |
| `coupled-harm-bo` | `1016968` | Cómo depende la tasa de transferencia negativa de lo que comparten dos ejecuciones |
| `HETERO-BO` | `ea106e4` | Lo mismo con un nivel de acoplamiento distinto en cada consulta |
| `BO_NOISE` | `f93fa1b` | Si conviene compartir números aleatorios dentro de un lote de simulaciones |
| `BO-ANTIPINSKER` | `8b4cdcb` | Decisiones bajo priors que comparten momentos con un proceso gaussiano |

**Corrección.** La especificación atribuye a `coupled-harm-bo` y `HETERO-BO` el «daño de selección». No es eso lo que miden: su «daño» es la probabilidad de que un método cueste más que otro por encima de un margen. No tratan el sobreajuste de la validación.

## 2. Solapamiento fuerte: `BO_IDEA_CLAUDE` contiene el candidato 1A.2

**La equivalencia. `[DEM]`** Sea $G_n(\theta)=\sqrt n(L(\theta)-\hat L_n(\theta))$ en el límite gaussiano, centrado y con covarianza $K$. Si $L$ es constante, observar $\hat L_n(\theta)$ equivale a observar $G(\theta)$ sin ruido, y
$$\sqrt n\;\mathbb E\big[L(\hat\theta)-\hat L_n(\hat\theta)\big]=\mathbb E\,G(\hat\theta).$$
El miembro derecho es, literalmente, el valor de una política de optimización bayesiana sin ruido con prior $GP(0,K)$, que es el objeto de aquel artículo.

| Resultado de allí | Lo que dice aquí |
|---|---|
| Teorema 2, ley de las rondas | Con $r$ rondas la brecha es al menos $r/R$ de la que se logra con $R$ |
| Corolario 4, recomendar un punto evaluado | El factor es $(R-1)/(r-1)$. **Es el caso de AutoML**, que devuelve una configuración ya evaluada |
| Teorema 8 | Esos factores no se pueden mejorar |
| Teorema 10 | El mayor cociente entre adaptarse y no adaptarse con $T$ evaluaciones es $(1+o(1))\sqrt{T/(2\ln T)}$ |

**Qué hacer.** Citarlo como resultado previo del mismo autor y presentar la traducción como corolario. No puede ser un teorema principal.

**Dónde deja de valer.** Con $L$ no constante el prior tiene media variable, y allí se demuestra que entonces no hay cota para el cociente de ganancias (proposición `prop:limits`, apartado a).

## 3. Solapamientos menores

| Repositorio | Pieza | Relación | Decisión |
|---|---|---|---|
| `BO_NOISE` | Compartir semilla reduce el arrepentimiento frente a semillas nuevas (0,69 en 27 simuladores) | Es la misma pregunta que usar la misma partición o rebarajarla. Nagler et al. obtienen que con *holdout* rebarajar ayuda. La diferencia plausible es que allí el ruido se promedia al repetir y aquí no | Discutir en 3B/R3. No reutilizar cifras |
| `BO_NOISE` | Convexidad del valor de información en la covarianza del ruido | Corolario de Jourdain y Pagès; no es del repositorio | Citar el original si hace falta |
| `coupled-harm-bo` | Particiones indexadas por configuración | Equivale a rebarajar por candidata | Citar al describir el diseño |
| `HETERO-BO` | Certificados por muestreo de importancia | Sin relación matemática con R1–R5 | No se usa |
| `BO-ANTIPINSKER` | Umbral aprendido de tareas pasadas (`SING-EB-BO`) | Se parece en espíritu a corregir por familia (R5), pero aprende de otras tareas | Citar si R5 usa bayes empírico |

## 4. Datos ya vistos

| Repositorio | Datos |
|---|---|
| `coupled-harm-bo` | 226 conjuntos reales de ajuste de hiperparámetros, de OpenML y PMLB |
| `HETERO-BO` | 180 de OpenML para la confirmación; su propia auditoría encontró al menos 17 solapados con los anteriores |
| `BO-ANTIPINSKER` | TabRepo: 241 conjuntos y 8 familias |

El protocolo de la Fase 4 debe declarar estos solapamientos y separar los conjuntos de desarrollo de los confirmatorios. Las preguntas son otras, pero los conjuntos no son nuevos para el autor.

**Añadido el 26-12-2026.** El estilo de *JMLR*, que se había copiado del clon de `HETERO-BO`, ya no se usa y se ha quitado. `paper/sn-jnl.cls` y `paper/sn-apacite.bst` son la plantilla pública de Springer Nature. Se tomaron de las fuentes de un artículo de arXiv (2512.23981); la clase coincide byte a byte en cuatro artículos distintos y el estilo de citas, en tres. Las conclusiones de la Fase 4 no usan ningún lema de los cinco repositorios.

## 5. Qué sería propio de este repositorio

E1 y R2–R5 de `PRIORITY_AUDIT.md`, §4. Ninguno aparece en los cinco repositorios. R1 tampoco, pero ya está publicado por otros autores (K12).

**Límite.** Solo se han revisado los cinco que cita la especificación. El autor tiene otros sobre optimización bayesiana, algunos de esta misma semana, que no se han abierto.
