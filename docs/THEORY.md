# Teoría

Etiquetas: `[DEM]` demostrado aquí, `[LEAN]` además verificado en Lean (`lean/`), `[NUM]` comprobado numéricamente, `[CONOCIDO]` ya publicado. Los descartes están en [`ERRATA_AND_KILLS.md`](ERRATA_AND_KILLS.md).

**Notación.** $L_i$ es el riesgo verdadero de la configuración $i$; $\hat L_i=L_i+\varepsilon_i$, su media en $m$ filas de validación. $T$ es el número de pruebas. $e_1\ge e_2\ge\dots$ son las medias de los estadísticos de orden, con $e_1$ la de la mejor puntuada.

## 1. Cuándo buscar más empeora a la ganadora

**Teorema 1 `[CONOCIDO]` `[LEAN: riesgo_eq, sin_overtuning]`.** Sea una reserva finita ordenada por puntuación, $S_k$ la probabilidad de puntuar igual o peor que el puesto $k$ ($S_0=1$, $S_n=0$) y $h_k$ el riesgo medio de ese puesto. Tras $T\ge1$ pruebas al azar, el riesgo esperado de la ganadora es
$$R(T)=h_0+\sum_{k}(h_{k+1}-h_k)\,S_{k+1}^{\,T}.$$
Si $h$ es creciente (puntuar mejor implica ser mejor en media), $R$ nunca sube.

*Prueba.* El puesto $k$ gana con probabilidad $S_k^T-S_{k+1}^T$. Se suma por partes. Si $h$ crece, cada sumando es un coeficiente no negativo por $S^T$ con $S\in[0,1]$, decreciente en $T$. $\square$

Es la versión finita del teorema 3.2 de Gui et al. (2026). `testigo_en_U` da un ejemplo exacto de tres configuraciones en que la curva baja y vuelve a subir.

## 2. Cuántas conviene promediar

**Modelo.** (M1) $\mathbb E[L_i\mid\hat L]=a+B\hat L_i$ con $0\le B\le1$: es exacto si calidad y ruido son normales e independientes, con $B=\tau^2/(\tau^2+s^2)$. (M2) Pérdida cuadrática, y entre dos de las elegidas la distancia cuadrática media de las predicciones vale $2\delta$.

**Proposición 2 `[DEM]` `[LEAN: ambiguedad]`.** Bajo (M1) y (M2), promediar las $k$ mejores tiene riesgo esperado, salvo constantes,
$$\rho(k)=-\frac Bk\sum_{i\le k}e_i-\Bigl(1-\frac1k\Bigr)\delta .$$

*Prueba.* Por la descomposición de la ambigüedad (Krogh y Vedelsby), el riesgo de la media es la media de los riesgos menos $\frac1{2k^2}\sum_{i,j}\|p_i-p_j\|^2$, cuya esperanza es $\frac{k(k-1)}{2k^2}2\delta$. La media de los riesgos sale de (M1), con $e_i$ medido hacia las puntuaciones buenas. $\square$

**Teorema 3 (regla exacta) `[DEM]` `[LEAN: coste_succ_sub, k_optimo]`.** Sea $D_k=\sum_{i\le k}i\,(e_i-e_{i+1})$. Entonces
$$\rho(k+1)-\rho(k)=\frac{B D_k-\delta}{k(k+1)},$$
$D_k$ es creciente, y $\rho$ alcanza su mínimo en el primer $k$ con $B D_k\ge\delta$ (o en $k=T$ si no hay ninguno).

*Prueba.* $\sum_{i\le k}(e_i-e_{k+1})=D_k$ por partes. Sustituyendo, $\frac1k\sum_{i\le k}e_i-\frac1{k+1}\sum_{i\le k+1}e_i=\frac{D_k}{k(k+1)}$, y el segundo término aporta $-\delta/(k(k+1))$. Como $e$ es decreciente, $D_k$ crece, así que la diferencia cambia de signo una sola vez. $\square$

No supone normalidad ni $T$ grande. Se comprobó antes en 20.000<!--@f2_ley_k:regla_exacta/casos--> casos al azar, con 0<!--@f2_ley_k:regla_exacta/fallos--> fallos `[NUM]`.

**Corolario 4 `[DEM]` `[LEAN: k_optimo_exponencial]`.** Si $i(e_i-e_{i+1})=\beta$ para todo $i$ (cola exponencial, por la representación de Rényi), entonces
$$k^*=\Bigl\lfloor\frac{\delta}{B\beta}\Bigr\rfloor+1 .$$

**Lectura para la normal.** Con $\sigma^2=\tau^2+s^2$, los espaciamientos se comportan como $\beta\approx\sigma/\sqrt{2\ln T}$ para $i$ fijo y $T\to\infty$, de modo que $k^*\approx\delta\,\sigma\sqrt{2\ln T}/\tau^2$. Conviene promediar más cuanto más ruido hay y cuanto más se ha buscado. Es una aproximación: con $T=1000$ el primer espaciamiento es 0,287<!--@f2_ley_k:normal/1000/primer_espaciamiento--> y la fórmula da 0,269<!--@f2_ley_k:normal/1000/raiz_teorica-->, y los siguientes crecen `[ARB]` (certificado hasta el 30.º), así que el corolario sobrestima $k^*$ cuando este es grande.

**Corolario 5 `[DEM]`.** Con $\delta>0$ fijo, $k$ fijo y errores normales, promediar $k$ gana a la ganadora para todo $T$ suficientemente grande: el coste $B(e_1-\frac1k\sum_{i\le k}e_i)$ tiende a 0 y el dividendo $(1-1/k)\delta$ no.

*Prueba.* $e_1-e_k\le\sum_{i<k}(e_i-e_{i+1})\to0$, porque los máximos normalizados convergen a la ley de Gumbel con escala $\sigma/\sqrt{2\ln T}\to0$, con convergencia de momentos. $\square$

**Precedente.** El mismo compromiso aparece en las estrategias evolutivas $(\mu/\mu,\lambda)$ de Beyer (1995): $\frac1k\sum e_i$ es su coeficiente de progreso y $1/k$ su «reparación genética». Lo que se añade es la regla exacta del teorema 3 y su lectura en selección de modelos.

## 3. El ruido que engaña es el que paga el dividendo

**Teorema 6 (dividendo logarítmico) `[DEM]` `[LEAN: exp_cota, dividendo_log]`.** En una fila, sean $\ell_i=-\ln p_i$ las pérdidas de los modelos, $\bar\ell=\sum w_i\ell_i$, $V=\sum w_i(\ell_i-\bar\ell)^2$ y $\ell_i-\bar\ell\le M$. Entonces
$$-\ln\sum_i w_ip_i\;\le\;\bar\ell-\ln\Bigl(1+\frac{V}{2(1+M)}\Bigr).$$

*Prueba.* Para $x\ge-M$ vale $e^x\ge1+x+\frac{x^2}{2(1+M)}$. Si $x\ge0$ es la cota de Taylor. Si $x=-t<0$, basta $2(1+t)e^{-t}\ge2-t^2$; la diferencia vale 0 en $t=0$ y su derivada es $2t(1-e^{-t})\ge0$. Se aplica a $x=\bar\ell-\ell_i$ y se promedia: el término lineal se anula. $\square$

**Lectura.** Promediando sobre filas, $\mathbb E V=\sum_i w_i\bigl[\operatorname{Var}(\ell_i-\bar\ell)+(L_i-\bar L)^2\bigr]$. El primer término es justo el ruido de validación que no es común a todos, el que hace ganar a un modelo por suerte. Con pérdida logarítmica no hace falta suponer nada más sobre la diversidad.

**Límite.** El teorema es fila a fila. Como el logaritmo es cóncavo, al promediar filas **no** se puede cambiar $V$ por $\mathbb EV$: si la dispersión se concentra en unas pocas filas, el dividendo es menor de lo que sugiere $\mathbb EV$.

**Proposición 7 (rescate) `[DEM]` `[LEAN: rescate]`.** Si la búsqueda cambia un modelo por otro peor en $\Delta\le z\sqrt{v/m}$, y la mezcla a medias de ambos tiene un dividendo de al menos $\kappa v$, la mezcla no es peor que el modelo abandonado en cuanto $z\le2\kappa\sqrt{mv}$.

*Prueba.* El riesgo de la mezcla es a lo sumo $R+\Delta/2-\kappa v$, y $\frac z2\sqrt{v/m}\le\kappa\sqrt{mv}\sqrt{v/m}=\kappa v$. $\square$

**Con pérdida logarítmica, $\kappa$ es explícita `[DEM]`.** Si $|\ell_1-\ell_2|\le2M$ en toda fila, vale $\kappa=\dfrac1{8(1+M)+4M^2}$. *Prueba.* En una fila con $d=\ell_1-\ell_2$, $V=d^2/4$ y las pérdidas pasan de la media en $|d|/2\le M$. Por el teorema 6 y $\ln(1+x)\ge x/(1+x)$, el dividendo es al menos $\frac{d^2}{8(1+M)+d^2}\ge\kappa d^2$. Se promedia y se usa $\mathbb E d^2\ge v$. $\square$

La hipótesis sobre $\Delta$ es natural: si gana el peor, la suerte ha compensado $\Delta$, y $z$ es el número de errores típicos que ha hecho falta. **Límite:** solo compara dos modelos. No demuestra que promediar las $k$ mejores iguale siempre a la parada ideal, y no es cierto siempre: basta que las $k$ mejores sean copias de un modelo malo.

## 4. Límites de la diversidad

**Teorema 8 `[CONOCIDO]` `[LEAN: techo_diversidad]`.** Con varianzas de al menos $\sigma^2$ y covarianzas de al menos $\rho\sigma^2$, $\rho\le1$, toda mezcla convexa de $N$ modelos tiene varianza al menos $\sigma^2\bigl(\rho+\frac{1-\rho}N\bigr)$.

**Hechos auxiliares `[CONOCIDO]` `[LEAN]`.** La pérdida logarítmica de una mezcla no supera la media de las pérdidas (`mezcla_log`). Promediar modelos calibrados puede dar uno descalibrado (`promedio_no_calibrado`). Con pesos sin restringir, la mezcla puede salirse de $[0,1]$ (`stacking_sin_restringir`).

## 5. Búsqueda adaptativa

**Proposición 9 `[DEM]`.** Si los $\hat L_i$ son intercambiables, también dadas las características que use la búsqueda, el mínimo de $T$ candidatos distintos tiene la misma ley con cualquier búsqueda, por adaptativa que sea. Si además $(L_i,\hat L_i)$ son conjuntamente intercambiables, también el riesgo del elegido.

*Prueba.* Condicionando en lo ya visto, el siguiente candidato, se elija como se elija, es una extracción sin reemplazo de los no vistos: por intercambiabilidad su ley condicional no depende del índice. Por inducción, la sucesión observada tiene la misma ley que la del orden fijo. $\square$

La ventaja de una búsqueda adaptativa, y el optimismo extra que mete, vienen solo de la estructura que hace predecible a un candidato a partir de otros. En las simulaciones de 1A ese extra no pasa del 45 %.

## 6. Lo que no se ha demostrado

- `[CONJ]` Que ninguna regla basada solo en la validación localice el $T^*$ de forma consistente (K11).
- Que (M1) y (M2) describan bien TabRepo. (M1) falla: el ruido no es normal ni homogéneo. Por eso el teorema 3 se usa para entender, no para elegir $k$. La regla que lo intentaba perdió frente a un $k$ fijo (K15).
- Ninguna de estas pruebas ha sido revisada por una persona. Lo marcado `[LEAN]` está comprobado por Lean; que los enunciados digan lo que se pretende sigue siendo cuestión de lectura.
