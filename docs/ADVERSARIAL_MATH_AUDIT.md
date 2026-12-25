# Auditoría matemática hostil

Fecha: 25-12-2026. La ha hecho el mismo sistema que escribió las pruebas, así que **no sustituye a una revisión humana**. Se buscó romper cada enunciado de [`THEORY.md`](THEORY.md).

| Enunciado | Ataque | Resultado |
|---|---|---|
| Teorema 1 | ¿Vale para $T=0$? ¿Y con empates? | No para $T=0$: se exige $T\ge1$, también en Lean. Con empates, $S_k$ se define por puestos y no cambia nada |
| Proposición 2 | ¿Es realista (M2)? | **Es fuerte.** La distancia entre las elegidas puede depender de $k$. Se usa para entender, no para elegir $k$ |
| Proposición 2 | Signo de $e_i$ | $e_i$ crece con la buena puntuación; el riesgo del puesto $i$ es una constante menos $Be_i$. Correcto |
| Teorema 3 | ¿Y si $BD_k$ nunca llega a $\delta$? | Faltaba: el óptimo es $k=T$. **Añadido** |
| Teorema 3 | ¿Depende de la normal? | No. Solo de que $e$ sea decreciente. Lean lo confirma |
| Corolario 4 | ¿Exacto para la normal? | No. Los espaciamientos crecen con $i$, así que da una cota superior de $k^*$. Certificado con Arb hasta $i=30$ con $T=1000$; el caso general **no** está probado |
| Corolario 5 | Convergencia de momentos de los máximos normales | Es un resultado estándar (Pickands, 1968), que se cita sin probar |
| Teorema 6 | Pasar de una fila a la media de filas | **Fallo de interpretación encontrado.** El logaritmo es cóncavo y no se puede cambiar $V$ por su media. Se añadió el límite |
| Teorema 6 | ¿Es ajustada la cota? | Cerca de $V=0$ da $V/(2(1+M))$ y el valor real es $\approx V/2$: pierde un factor $1+M$, y $M$ puede ser grande con pérdida logarítmica |
| Proposición 7 | ¿Demuestra que promediar $k$ gana a la parada ideal? | **No.** Solo compara dos modelos. Contraejemplo a la versión fuerte: las $k$ mejores son copias de un modelo malo |
| Proposición 7 | ¿Es $\kappa v$ una hipótesis vacía? | No: con pérdida logarítmica y diferencias acotadas se añadió una $\kappa$ explícita |
| Teorema 8 | ¿Correlación negativa? | Vale para cualquier $\rho\le1$ |
| Proposición 9 | ¿Y si la búsqueda usa hiperparámetros? | Hacía falta intercambiabilidad **dadas** las características. **Añadido** |

## Qué dice la teoría y qué no

- **Dice** cuándo compensa añadir una más a la media, en un modelo sencillo, y que el ruido que engaña al elegir es también diversidad que se aprovecha al promediar.
- **No dice** que promediar gane siempre. Eso es una pregunta empírica, y la contesta la Fase 4.
- El teorema 1 no es nuevo (Gui et al., 2026). El compromiso de la sección 2 es conocido en estrategias evolutivas (Beyer, 1995).
