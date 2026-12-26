# Lista para enviar a *Machine Learning* (Springer)

Estado: preparado con la plantilla de la revista, **sin enviar**. Los huecos que debe rellenar el autor salen en negrita y entre corchetes en los PDF.

## Por qué esta revista

- **Encaja:** publica estudios empíricos sobre aprendizaje y selección de modelos.
- **Q1** en [SCImago 2025](https://www.scimagojr.com/journalsearch.php?q=24775&tip=sid) (SJR 1,027). La [página de la revista](https://link.springer.com/journal/10994) da un factor de impacto de 4,9 y una mediana de 5 días hasta la primera decisión: muchos artículos se rechazan sin revisión.
- **Gratis** por la vía de suscripción. El acceso abierto es opcional y de pago.
- **Permite usar IA** si se documenta en los métodos, se declara al final y una persona asume la responsabilidad ([guía de Springer Nature](https://group.springernature.com/gp/group/ai/ai-guidance-for-our-researchers-and-communities)).

| Descartada | Motivo |
|---|---|
| *TMLR* | [Espera](https://jmlr.org/tmlr/faq.html) que ideas, afirmaciones y resultados sean de origen humano. Desde enero de 2027 puede [entrevistar a los autores](https://blog.tmlr.org/2026/towards-more-ambitious-and-responsible-research/) |
| *JMLR* | Q1, pero la novedad es modesta para su nivel |
| *Data Mining and Knowledge Discovery* | Buena opción, pero no acepta lo que haya rechazado *Machine Learning*, ni al revés |

**Plan B:** [*DMLR*](https://data.mlr.press/submissions.html). Incluye en su ámbito los experimentos registrados y la metodología de evaluación. Pide un apartado de impacto social. No he comprobado su cuartil.

## Hecho

- [x] Plantilla `sn-jnl` de Springer Nature con referencias APA; compila sin avisos. 31 páginas
- [x] Resumen de 150 a 250 palabras y sin citas
- [x] Hoja informativa de dos páginas (`information_sheet.pdf`). **Es obligatoria:** sin ella devuelven el artículo sin revisar
- [x] Carta (`cover_letter.pdf`)
- [x] Apartado de uso de IA (§5.1) y declaraciones finales
- [x] Cifras, tablas y figuras generadas por programa: `python paper/check_numbers.py`
- [x] Protocolos con SHA-256 publicados antes de descargar los datos
- [x] Lean sin `sorry`; axiomas estándar
- [x] Las nueve hipótesis se informan, también las cinco no confirmadas

## Pendiente del autor

- [ ] **Leer y comprobar las pruebas, los análisis y el texto.** La declaración de IA exige asumir la responsabilidad y no se puede firmar sin hacerlo
- [ ] Nombre, afiliación, correo y ORCID
- [ ] Versión del modelo de IA (§5.1), financiación, conflictos de interés y contribuciones
- [ ] De tres a cinco revisores independientes
- [ ] Archivar el repositorio con DOI (por ejemplo, en Zenodo) y ponerlo en «Code availability»
- [ ] Confirmar que no hay trabajos propios que se solapen
- [ ] **Abrir la [guía para autores](https://link.springer.com/journal/10994/submission-guidelines) y mirar tres cosas.** Su web devolvió un error (503) y solo se leyó a través de un buscador: si la revisión es anónima, el estilo de referencias y si hay límite de páginas
- [ ] Si la revisión es anónima, quitar el nombre, la dirección del repositorio y las menciones a trabajos propios
- [ ] Leer completos Cui y Yang (2026) y Caruana et al. (2004, 2006), que solo se conocen por resúmenes o por otros artículos
