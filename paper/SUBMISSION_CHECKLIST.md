# Lista para enviar

Estado: borrador completo, **sin enviar**. Lo marcado lo comprueba un programa o se ha verificado; lo demás depende de una persona.

## Hecho

- [x] Compila sin avisos con el estilo de *JMLR*: `cd paper && latexmk -pdf main.tex`
- [x] Todas las cifras decimales salen de `results/` y se comprueban: `python paper/check_numbers.py`
- [x] Tablas y figuras se generan con `make_tables.py` y `make_figures.py`
- [x] Las 35 referencias existen; título, autores y año comprobados en arXiv u OpenAlex
- [x] Las siete hipótesis se informan, también las cuatro no confirmadas
- [x] Protocolos con SHA-256 publicados antes de descargar los datos
- [x] Lean sin `sorry`; axiomas estándar
- [x] Revisión adversarial y correcciones: `REVIEWER_2_AUDIT.md`
- [x] Se declara el uso de una herramienta de IA

## Pendiente del autor

- [ ] Nombre, afiliación, correo y ORCID (en `main.tex` hay marcadores)
- [ ] **Leer y comprobar las pruebas del apéndice A.** Nadie lo ha hecho todavía
- [ ] Decidir la revista. Ajustar la declaración de IA a su política
- [ ] Leer completos los artículos citados solo por su resumen (columna «Leído» de `docs/PRIORITY_AUDIT.md`), sobre todo Cui y Yang (2026) y Caruana et al. (2004, 2006)
- [ ] Repetir la búsqueda de precedentes justo antes de enviar: Gui et al. y Misra et al. son de hace semanas
- [ ] Añadir la dirección del repositorio y una versión archivada con DOI
- [ ] Financiación y conflictos de interés
- [ ] Si la revisión es anónima, quitar las menciones al repositorio
- [ ] Avisar, si se quiere, a los autores de Khalaf et al. (2025) del contraejemplo del apéndice C antes de publicarlo
