# Revisión n.º 3: repaso completo y adaptación a *Machine Learning*

Fecha: 26-12-2026. **La ha hecho el mismo sistema que escribió el artículo.** No sustituye a una revisión humana.

## Qué se volvió a comprobar

| | Cómo | Resultado |
|---|---|---|
| **H2** | Código nuevo que no importa nada del proyecto, con otras semillas y otra rejilla (`experiments/f5_independiente.py`) | Gana en 38<!--@f5_independiente:resumen/frente_a_fija/gana--> de 44<!--@f5_independiente:resumen/frente_a_fija/n-->; el original, en 39<!--@f4_confirmacion:analisis/azar_100_test/k20_frente_a/parada_ideal/gana--> |
| **Lectura de los datos y pérdidas** | Comparación con las tablas de error que publicó Syne Tune (`experiments/f5_externo.py`) | Coinciden 347<!--@f5_externo:resumen/coinciden--> de 348<!--@f5_externo:resumen/pares--> |
| **Conjuntos del mismo origen** | Cada grupo cuenta una sola vez | H2 gana en 30<!--@f5_independiente:resumen/original_por_grupos/gana--> de 34<!--@f5_independiente:resumen/original_por_grupos/n--> grupos |
| **Validación pequeña simulada** | Estudio nuevo con 400 filas de entrenamiento y protocolo previo | Se confirma: [`docs/STUDY2_RESULTS.md`](../docs/STUDY2_RESULTS.md) |
| **Teoría** | Pruebas releídas y seis comprobaciones numéricas nuevas (`tests/test_teoria.py`) | Sin errores de fondo; dos enunciados imprecisos |
| **Precedentes** | Búsqueda repetida el 25-12-2026 | Ningún competidor directo; dos trabajos que faltaba citar |

## Qué se corrigió

| Dónde | Problema | Cambio |
|---|---|---|
| Trabajos relacionados | **Faltaba evidencia en contra:** según Purucker y Beel (2022), ensamblar sale peor que la mejor sola cuando hay conjuntos pequeños | Se cita y se explica en qué difiere |
| Corolario 4 | Faltaban el tope $T$ y la condición $B>0$ | Añadidos; se dice que Lean cubre el caso sin tope |
| Corolario 5 | Con $k=1$ no dice nada | Pide $k\ge2$ |
| Interpretación | Se daba a entender que promediar ayuda porque evita el *overtuning* | El estudio 2 muestra que ayuda también donde casi no lo hay |
| Uso de IA | Estaba en una nota final | Apartado propio en los métodos y declaración final, como pide Springer Nature |
| Bibliografía | Sin DOI | 13 DOI, comprobados por título y año en OpenAlex |

## Lo que un revisor puede seguir objetando

1. **Novedad modesta.** Que promediar gana a elegir una es conocido. Lo nuevo es el rival, las dos pruebas con protocolo previo y los límites.
2. **Un Caruana mejorado empata** con 100 filas y gana con validación cruzada.
3. **Los dos estudios comparten 14<!--@f5_extra:S1/vistos/n--> conjuntos** y todo es tabular.
4. **Prerregistro propio:** las fechas salen de commits, no de un registro externo.
5. **Gran parte del trabajo la hizo una IA.** Springer lo permite si se declara y una persona responde de él. Un editor puede verlo con recelo.
