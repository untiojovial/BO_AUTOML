# Errores y descartes

Abierto en la Fase 0 (24-12-2026). Recoge lo que la especificación daba por cierto y no lo es, con su prueba o contraejemplo.

Etiquetas: `[DEM]` demostrado aquí; `[NUM]` cuadratura en coma flotante; `[CONJ]` sin demostrar; `[CONOCIDO]` publicado. Las cifras salen de `experiments/phase0_checks.py`, y `--verificar` comprueba que coinciden con este texto.

Notación: $n$ es el tamaño de validación, $L$ la pérdida poblacional, $\hat L$ la de validación y $\hat\theta_T$ la mejor de $T$ candidatas según $\hat L$.

| | Enunciado de la especificación | Resultado |
|---|---|---|
| K1 | 1A.1: con $\lambda_j\asymp j^{-\alpha}$ y $\alpha>1$ el sobreajuste satura | **Falso** como implicación |
| K2 | 1A.2: factor adaptativo en función de $(T,R,\rho,n)$ para el bloque equicorrelacionado | **Vale 1 siempre** |
| K3 | 1B: el riesgo de test tiene forma de U | **Falso** en general: puede bajar siempre |
| K4 | 1B: más allá de $T^*$ cada iteración empeora | **Cierto si las familias son heterogéneas** |
| K5 | 1B: $T^*$ explícito y mínimo único | Forma cerrada sí; unicidad, con matices |
| K6 | 2A: Caruana es Frank–Wolfe; hay un umbral $M^*(n,r_{\rm eff})$ | **Falsas las dos** |
| K7 | 2B.1: techo de ganancia con $Q\ge Q_0$ | **Falso** con $Q$; cierto con correlaciones |
| K8 | 2B.2: promediar conserva la calibración y apilar la degrada | **Falso** como regla general |
| K9 | 3A: forma cerrada de la partición; pérdida del 80/20 en los extremos | Cerrada solo si $\gamma=1/2$; la pérdida está acotada |
| K10 | 3B: teorema de saturación en $K$ | **Ya publicado** para candidatas fijas |
| K11 | 4: detectar $T^*$ mirando solo los residuos | Imposible sin un supuesto sobre las familias `[CONJ]` |

## K1. El espectro no decide si el sobreajuste satura

**(a) `[DEM]`** Sea $\Theta=\{\pm1\}^d$ con medida uniforme y $G(s)=\sum_{j\le d}j^{-\alpha/2}s_jg_j$, con $g_j$ normales independientes. Las coordenadas $s_j$ son autofunciones ortonormales acotadas por 1, con autovalores exactos $j^{-\alpha}$. Entonces
$$\mathbb E\sup_sG(s)=\sqrt{2/\pi}\,\sum_{j\le d}j^{-\alpha/2},$$
que diverge con $d$ si y solo si $\alpha\le2$. Para $1<\alpha\le2$ la traza es finita y el supremo no.

Con $\alpha=1{,}5$ el supremo vale 1,9<!--k1_espectro/sup_hipercubo_en_desviaciones_tipicas/1.5/10-->, 9,4<!--k1_espectro/sup_hipercubo_en_desviaciones_tipicas/1.5/1000--> y 60,8<!--k1_espectro/sup_hipercubo_en_desviaciones_tipicas/1.5/1000000--> desviaciones típicas para $d=10,10^3,10^6$. Con $\alpha=3$ se queda en 1,9<!--k1_espectro/sup_hipercubo_en_desviaciones_tipicas/3.0/1000000-->.

**(b) `[DEM]`** Sin acotar las autofunciones falla para todo $\alpha>1$. Basta tomar $G_1,G_2,\dots$ normales independientes con la medida $p_j\propto j^{-\alpha}$: los autovalores son $p_j$ y el supremo es infinito.

**Qué queda.** Si se añade $\gamma_2(\Theta,d_K)<\infty$ como hipótesis, el enunciado es cierto, pero es el teorema de Fernique–Talagrand `[CONOCIDO]`. Que valga también para búsqueda adaptativa es inmediato, porque ninguna selección supera al supremo.

## K2. En el bloque equicorrelacionado adaptarse no aporta nada

**`[DEM]`** Sean los pares $(L_i,G_i)$ intercambiables entre candidatas. Toda política que evalúe $T$ candidatas distintas y devuelva la de menor $\hat L$ tiene la misma brecha esperada, sea cual sea $R$.

*Prueba.* Por intercambiabilidad, dados los pares de las candidatas ya evaluadas, la ley del siguiente par es la misma para cualquier candidata nueva. La elección depende solo de lo observado, así que por inducción los $T$ pares tienen la ley de $(L_1,G_1),\dots,(L_T,G_T)$. $\square$

Con $\Sigma=(1-\rho)I+\rho\mathbf 1\mathbf 1^\top$ y $L$ constante, $\sqrt n$ por la brecha es $\sqrt{1-\rho}\;\mathbb E\max_{t\le T}g_t$ para todo $R$. Enumeradas todas las políticas adaptativas de tres consultas sobre cinco candidatas binarias, el valor es siempre 1461/2000<!--k2_intercambiable/valor-->.

**Con covarianza general** el problema ya está resuelto en `BO_IDEA_CLAUDE`: véase `REUSE_AND_OVERLAP.md`, §2.

## K3. Con error homogéneo no hay curva en U

**`[DEM]`** Sean $(L_t,\varepsilon_t)$ independientes e idénticamente distribuidos, con $\varepsilon_t$ independiente de $L_t$ y de densidad log-cóncava, por ejemplo gaussiana. Sea $\hat L_t=L_t+\varepsilon_t$. Entonces $T\mapsto\mathbb E L(\hat\theta_T)$ es **no creciente**. Sigue siendo cierto si se suma a todas las candidatas un mismo error común.

*Prueba.* Con ruido log-cóncavo, $(L,\hat L)$ tiene cociente de verosimilitudes monótono, luego $h(x)=\mathbb E[L\mid\hat L=x]$ es no decreciente. Además $\mathbb E L(\hat\theta_T)=\mathbb E\,h(\min_t\hat L_t)$, y el mínimo decrece estocásticamente con $T$. El error común no altera la selección. $\square$

**Por qué engaña la especificación.** Suma $c_1T^{-\beta}$ y la brecha $\mathbb E[L-\hat L]$. Esa suma es una **cota superior** del exceso de riesgo, no su valor. La brecha crece con $T$ aunque el riesgo baje.

**Ejemplo `[NUM]`.** Pérdidas $L=\sqrt U$ con $U$ uniforme, de modo que el mejor de $T$ decae como $T^{-1/2}$, y $n=100$. La cota tiene su mínimo en $T=$ 128<!--k3_sin_u/T_que_minimiza_la_cota-->. El riesgo exacto ahí es 0,131<!--k3_sin_u/riesgo_en_ese_T--> y sigue bajando hasta 0,050<!--k3_sin_u/riesgo_en_T_max--> con $T=2^{20}$. Parar donde dice la cota costaría 2,6 veces más riesgo.

**Precedentes.** Ng (1997) y Kwa et al. (2024, teorema 6) tratan el mismo mecanismo. Véase `PRIORITY_AUDIT.md`, §2.

## K4. La U aparece cuando las familias son distintas

Dos familias al 50 %: A con pérdida 0,20 y B con 0,23. $n=400$. `[NUM]`

| Caso | Mejor $T$ (rejilla) | Riesgo en ese $T$ | Con $T=1$ | Con $T=2^{21}$ |
|---|---|---|---|---|
| B tiene más ruido por muestra (0,5 frente a 0,3) | 10<!--k4_con_u/ruido_distinto/T_optimo--> | 0,2057<!--k4_con_u/ruido_distinto/riesgo_minimo--> | 0,2150<!--k4_con_u/ruido_distinto/riesgo_T1--> | 0,2299<!--k4_con_u/ruido_distinto/riesgo_T_max--> |
| Mismo ruido; las de A son copias de un modelo y las de B son independientes | 3<!--k4_con_u/correlacion_distinta/T_optimo--> | 0,2095<!--k4_con_u/correlacion_distinta/riesgo_minimo--> | 0,2150<!--k4_con_u/correlacion_distinta/riesgo_T1--> | 0,2300<!--k4_con_u/correlacion_distinta/riesgo_T_max--> |

En ambos casos buscar mucho acaba siendo **peor que no buscar**. Con ruido distinto, la familia peor gana el 99,7<!--k4_con_u/ruido_distinto/prob_familia_B_en_T_max*100--> % de las veces al final. Es lo que describe TabArena en su apéndice A.6.

## K5. La suma de la especificación, resuelta

Con $\psi=\log T$ y $\beta c_1T^{-\beta}=c_2/(2\sqrt{n\log T})$ el mínimo local es
$$T^*=\exp\Big\{-\tfrac1{2\beta}W_{-1}\Big(-\tfrac{c_2^2}{2\beta c_1^2n}\Big)\Big\},\qquad n\ge\frac{e\,c_2^2}{2\beta c_1^2},$$
con $W_{-1}$ la rama inferior de Lambert. `[DEM]`, por cálculo directo. Tres matices:

- Por debajo de ese $n$ no hay mínimo interior.
- La curva **sube** al salir de $T=1$, porque $\sqrt{\log T}$ tiene pendiente infinita ahí. Hay un máximo local antes del mínimo, así que no es una U.
- Con $\psi=T$, el peor caso adaptativo, sale $T^*=(2\beta c_1\sqrt n/c_2)^{2/(2\beta+1)}$.

Todo esto minimiza una cota, no el riesgo (K3).

## K6. Caruana

**No es Frank–Wolfe. `[DEM]`** Con pérdida cuadrática y pesos $w$ tras $k$ pasos, Caruana elige el $i$ que minimiza $2k(\hat Gw)_i+\hat G_{ii}$. Frank–Wolfe minimiza solo $(\hat Gw)_i$. El término $\hat G_{ii}$ penaliza a los modelos con más error propio. Con la matriz de Gram racional del script, Frank–Wolfe elige el modelo 2<!--k6_caruana/frank_wolfe_elige--> y Caruana el 3<!--k6_caruana/caruana_elige-->. El paso de Caruana es el de los algoritmos voraces de Jones, Barron y Li–Barron.

**No hay un umbral universal $M^*$. `[DEM]` y raíz `[NUM]`** Sean los errores $e_1\sim N(0,1)$ y $e_2=e_1+d$, con $d$ independiente de varianza $\tau^2$. El óptimo poblacional es usar solo el modelo 1. Condicionado a $\|d\|^2=n\tau^2$, el peso empírico sin restringir de $e_2$ es $y\sim N(0,1/(n\tau^2))$. El exceso de riesgo dividido por $\tau^2$ es $\mathbb E[\min(\max(y,0),1)^2]$ para el conjunto convexo, que es el límite $M\to\infty$, y $P(y>1/2)$ para el ganador único.

- Si $n\tau^2>$ 12,0<!--k6_caruana/n_tau2_critico-->, el conjunto es peor que el ganador único.
- Si es menor, es mejor.

El signo depende de $\tau^2$, es decir, de cuánto se parecen los modelos, y no solo de $n$ y del rango efectivo.

## K7. El techo de diversidad

**Con correlaciones es cierto. `[DEM]`** Si $\Sigma_{ij}\ge\rho_0\sigma_i\sigma_j$ con $0\le\rho_0\le1$, para todo $w\in\Delta_T$
$$w^\top\Sigma w\ \ge\ \rho_0\Big(\sum_iw_i\sigma_i\Big)^2+(1-\rho_0)\sum_iw_i^2\sigma_i^2\ \ge\ \sigma_{\min}^2\Big(\rho_0+\frac{1-\rho_0}T\Big).$$
Hay igualdad con varianzas iguales y pesos uniformes. Es elemental y próximo a Breiman (2001). La ganancia relativa máxima es $(1-\rho_0)(1-1/T)$.

**Con el estadístico $Q$ es falso. `[DEM]`** Dos clasificadores de tres clases aciertan los dos en media muestra y fallan los dos en la otra media, así que $Q=$ 1<!--k7_techo/tres_clases/Q-->. En la mitad que fallan dan $(0{,}45,0{,}40,0{,}15)$ y $(0{,}15,0{,}40,0{,}45)$, y la clase correcta es la segunda. El promedio $(0{,}30,0{,}40,0{,}30)$ acierta. Cada uno acierta 1/2<!--k7_techo/tres_clases/acierto_individual-->; el conjunto, siempre.

**En clasificación binaria** el techo existe, pero $Q$ no lo fija. Con $Q=0{,}961$ y la misma tasa de error $p$ en los dos modelos, la reducción relativa máxima del error es `[NUM]`:

| $p$ | Correlación | Reducción máxima |
|---|---|---|
| 0,3 | 0,73<!--k7_techo/binario_Q_0.961/0.3/correlacion--> | 19<!--k7_techo/binario_Q_0.961/0.3/ganancia_relativa_maxima*100--> % |
| 0,1 | 0,62<!--k7_techo/binario_Q_0.961/0.1/correlacion--> | 34<!--k7_techo/binario_Q_0.961/0.1/ganancia_relativa_maxima*100--> % |
| 0,01 | 0,26<!--k7_techo/binario_Q_0.961/0.01/correlacion--> | 73<!--k7_techo/binario_Q_0.961/0.01/ganancia_relativa_maxima*100--> % |

Esto afecta a una frase de arXiv:2605.18696, no a su proposición. La proposición acota la ganancia por la fracción de casos en que las **etiquetas** difieren, y es correcta. Lo que no se sigue es que un $Q$ alto implique que esa fracción sea pequeña.

## K8. Calibración

**Jensen no necesita calibración `[CONOCIDO]`.** Toda combinación convexa tiene pérdida logarítmica y de Brier menor o igual que la **media ponderada** de las pérdidas, estén o no calibrados los modelos. No garantiza nada frente al mejor.

**Promediar no conserva la calibración `[CONOCIDO]`** (Ranjan y Gneiting, 2010). Ejemplo exacto: dos bits independientes, $P(Y=1\mid x)=0{,}1,\ 0{,}5,\ 0{,}5,\ 0{,}9$, y cada modelo ve un bit. Ambos están calibrados. Cuando los dos bits valen 1, el promedio dice 7/10<!--k8_calibracion/promedio_en_(1,1)--> y la verdad es 9/10<!--k8_calibracion/verdad_en_(1,1)-->.

**Apilar puede mejorar la pérdida logarítmica.** En ese ejemplo, con población infinita: 0,611<!--k8_calibracion/logloss_individual--> cada modelo, 0,567<!--k8_calibracion/logloss_mejor_convexa--> la mejor combinación convexa y 0,509<!--k8_calibracion/logloss_stacking_logistico--> el apilado logístico, que recupera la verdad exacta. Lo que puede salir mal es la estimación con $n$ finito. El enunciado correcto compara ese coste, de orden $T/n$, con el sesgo de la combinación convexa.

## K9. Partición entrenamiento/validación

Se minimiza $f(r)=A(1-r)^{-\gamma}+B\,r^{-1/2}$, con $A\propto N^{-\gamma}$ y $B\propto\sqrt{\psi(T)/N}$. El mínimo es único `[DEM]`: la condición de primer orden es $r^{3/2}(1-r)^{-(\gamma+1)}=B/(2\gamma A)$, con lado izquierdo creciente de 0 a ∞.

- **Forma cerrada** con $\gamma=1/2$: $r^*=1/(1+(A/B)^{2/3})$, que no depende de $N$. Para $\gamma$ general, no la he encontrado.
- **Con $N\to\infty$**, $r^*\to1$ si $\gamma>1/2$ y $r^*\to0$ si $\gamma<1/2$.
- **La regla 80/20 pierde como mucho un factor $\max\{\sqrt5,(5/4)^\gamma\}$. `[DEM]`** Cada sumando de $f(0{,}2)$ es a lo sumo ese factor por el sumando correspondiente de $f(r^*)$. En la rejilla del script el peor caso es 2,236<!--k9_particion/peor_cociente_80_20-->. No hay, por tanto, un fallo ilimitado en los extremos.

Igual que en 1B, esto optimiza una cota.

## K10. Saturación en $K$

`[CONOCIDO]` Nagler et al. (2024), teorema 2.1 y tabla 1: con candidatas fijas, la covarianza límite de la validación cruzada de $M$ particiones es la misma para todo $M$, y la del *holdout* es $1/\alpha$ veces mayor. Pasar de 5 a 10 solo cambia términos de orden superior. Lo que dejan fuera, y declaran como limitación, es la búsqueda adaptativa.

## K11. Qué no puede hacer `GUARD-AUTOML`

Bajo K3 parar antes siempre perjudica o no cambia nada, así que un detector válido debe **no parar nunca** ahí. Bajo K4 sí conviene. Los dos casos se distinguen por la relación entre $L$ y el ruido de cada familia. El espectro de los residuos informa del ruido, pero $L$ solo se conoce con un error del mismo orden, $n^{-1/2}$, que el efecto buscado.

`[CONJ]` Ninguna regla que use solo la matriz de residuos localiza $T^*$ de forma consistente sin un supuesto sobre las familias. Se probaría con un argumento de dos puntos.

## Referencias mal citadas en la especificación

| Dice | Es |
|---|---|
| Russo–Zou, *JMLR* 2019 | *IEEE Trans. Inf. Theory* 66(1):302–323; en línea en octubre de 2019 |
| *Foundations and Trends*, nov. 2026, «post-selection HPO» | Probablemente Farzaneh y Simeone, *FnT in **Signal Processing*** 20(4):321–462, 2-12-2026. Trata de garantías estadísticas al elegir hiperparámetros tras entrenar |
