# Revisión adversarial n.º 2

Fecha: 25-12-2026. Sobre el primer borrador completo de `main.tex`, leído como lo haría un revisor hostil de *JMLR*. **La ha hecho el mismo sistema que escribió el artículo**, así que no sustituye a una revisión humana.

**Veredicto simulado: *major revision*.** Había cuatro problemas graves. Los cuatro están corregidos en el texto, y dos obligaron a rebajar conclusiones.

## Graves

| | Objeción | Comprobación | Qué se cambió |
|---|---|---|---|
| **G1** | «Parada ideal» promete demasiado: es el mejor $T$ **fijo** por conjunto. Una regla que se adapte a cada ejecución podría ganar | Cierto. Un oráculo por ejecución gana a la media de 20: 0,092<!--@f4_robustez:resumen/100/k20_menos_ideal_por_repeticion/mediana--> márgenes; la media vence en 4<!--@f4_robustez:resumen/100/k20_menos_ideal_por_repeticion/gana--> de 44 | Pasa a llamarse *best fixed stopping* en todo el texto. El límite consta en el resumen, la introducción y §6.3 |
| **G2** | $R(T_{\max})-\min_T R(T)$ nunca es negativo: el ruido lo infla | Cierto. Mediana de 0,084<!--@f4_confirmacion:analisis/azar_100_test/ot_una/mediana--> a 0,034<!--@f4_ot_exacto:resumen/100_test/directo/mediana-->; prevalencia de 16<!--@f4_confirmacion:analisis/azar_100_test/ot_una/prevalencia--> a 15<!--@f4_ot_exacto:resumen/100_test/directo/prevalencia-->. H1 aguanta; H3 pierde su señal (21<!--@f4_robustez:resumen/100/ot_k20_menos_una_cruzado/gana--> de 44) | Se informa del valor corregido, y H3 se presenta como probable artefacto |
| **G3** | H5 compara con un Caruana básico; sus autores ya publicaron mejoras | Cierto. Con recorte, inicio ordenado y bolsas empatan (23<!--@f4_robustez:resumen/100/k20_menos_caruana_mejorado/gana--> de 44) | H5 se declara frágil. La recomendación ya no es «pesos iguales», sino «no depender de una» |
| **G4** | Los seis excluidos podrían cambiar el resultado | Contados como derrotas, H2 aguanta (39<!--@f4_robustez:resumen/excluidos_como_derrota/parada_ideal/gana--> de 50<!--@f4_robustez:resumen/excluidos_como_derrota/parada_ideal/n-->) y H5 no | Consta en §6.3 |

## Errores de hecho en el borrador

| Dónde | Qué decía | Corrección |
|---|---|---|
| §4.4 | El optimismo extra de la búsqueda adaptativa «desaparece en los dos extremos» | Falso con señal: con ruido blanco vale 1,23<!--@f1_adaptativo:celdas/5/cociente_T16-->. Ahora: máximo en suavidad intermedia y nulo solo con ruido blanco puro |
| §2 | La parada temprana de Makarova «no redujo mucho» el *overtuning* en Schneider et al. | Incompleto: lo redujo de forma significativa, aunque poco, y el test empeoró casi tantas veces como mejoró |
| §2 | Lévesque et al. afirman que quedarse con una sobreajusta | Dicen que **puede** sobreajustar |
| §2 | Caruana et al. avisan del sobreajuste «con conjuntos pequeños» | No se pudo abrir el original. Solo se dice lo que confirman Lévesque et al. y el resumen de 2006 |
| §4.2 | Puntuaciones «estandarizadas» que luego se multiplican por $\sigma$ | Son puntuaciones sin estandarizar |
| §4.1 | El *overtuning* exige que las mejores puntuadas sean peores «en lo más alto» | Basta con que ocurra en algún puesto; lo alto importa en búsquedas largas |
| §6.5 | El modelo «capta bien» el mejor $k$ | Ordena bien, pero se queda corto: 13<!--@f4_robustez:resumen/400/k_teoria_mediano--> frente a 50<!--@f4_robustez:resumen/400/k_mejor_mediano--> con 400 filas |
| Ap. B | Catorce teoremas en Lean | Catorce principales y tres lemas auxiliares |

## Objeciones que quedan abiertas

1. **Novedad modesta.** Que promediar gana a elegir uno es conocido. Lo nuevo es la comparación prerregistrada con la mejor parada fija, dónde deja de servir y el resultado negativo sobre las familias. La teoría es elemental.
2. **Validación pequeña simulada.** Los modelos se entrenaron con más datos de los que habría en un caso real con 100 filas de validación.
3. **Una sola colección y un solo pliegue**, ya usada por el autor en forma agregada.
4. **Prerregistro propio.** Las fechas salen de commits propios, no de un registro externo.
5. **El umbral de 0,05 márgenes es un juicio.** H4 y H6 se quedan muy cerca.
6. **Rivales de implementación propia:** *Thresholdout*, Makarova et al. y GUARD.
7. **Nadie ha revisado las pruebas ni el texto** más allá de lo que comprueba Lean.

## Opinión sobre el destino

El resultado es útil y está bien acotado, pero no es un trabajo para *Annals of Statistics*. *JMLR* pediría probablemente datos con validación pequeña de verdad y más teoría. Encajaría mejor en *TMLR*, en la conferencia de AutoML o en *DMLR*.
