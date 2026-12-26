# Estudio 2: resultados

Fecha: 25-12-2026. Protocolo publicado en `6b43486` ([`PROTOCOL_STUDY2.md`](PROTOCOL_STUDY2.md)) antes de descargar los datos. Se ejecutó una vez, sin cambios. Los 23 conjuntos se descargaron y ninguno falló.

**Dictamen: S1, la principal, se confirma. S2 no:** es significativa, pero el efecto no llega al mínimo de 0,05 márgenes.

| | Enunciado | Gana | Efecto mediano | ¿Se confirma? |
|---|---|---|---|---|
| **S1** | Retención 400/100: la media de 20 gana a la mejor parada fija | 21<!--@f5_confirmacion:hipotesis/S1/gana--> de 23<!--@f5_confirmacion:n--> | −0,199<!--@f5_confirmacion:hipotesis/S1/efecto_mediano--> | **Sí** |
| S2 | Validación cruzada: la media de 20 gana a la mejor | 20<!--@f5_confirmacion:hipotesis/S2/gana--> de 23<!--@f5_confirmacion:n--> | −0,035<!--@f5_confirmacion:hipotesis/S2/efecto_mediano--> | No |

- **Tamaño:** la pérdida baja un 4,9<!--@f5_confirmacion:resumen/A/pct_frente_a_fija*-1--> % en S1 y un 0,8<!--@f5_confirmacion:resumen/B/pct_frente_a_una*-1--> % en S2.
- **Conjuntos que no estaban en el estudio 1:** S1 gana en 8<!--@f5_extra:S1/nuevos/gana--> de 9<!--@f5_extra:S1/nuevos/n-->.
- **Aquí apenas hay *overtuning*:** 5<!--@f5_confirmacion:resumen/A/ot/prevalencia--> de 23 conjuntos, y en 13<!--@f5_extra:mejor_no_parar/A--> lo mejor es no parar. La ventaja no viene solo de evitar una búsqueda demasiado larga: promediar quita varianza que ninguna parada quita.
- **Caruana mejorado empata con retención** (11<!--@f5_confirmacion:resumen/A/k20_menos/caruana_mejorado/gana--> de 23 para la media) **y gana con validación cruzada** (la media solo vence en 7<!--@f5_confirmacion:resumen/B/k20_menos/caruana_mejorado/gana-->).
- **Retención y media de 20, frente a validación cruzada y quedarse con la mejor:** la segunda gana en 15<!--@f5_extra:A_k20_menos_B_una/pierde--> de 23, por una mediana de 0,014<!--@f5_confirmacion:resumen/A_k20_menos_B_una/mediana--> márgenes y con cinco veces más entrenamientos. Exploratorio.

**Aviso.** En `topo_2_1` y `yprop_4_1` algunos modelos de regresión extrapolan de forma disparatada, y ni la mejor parada fija mejora a predecir la media. Por eso no se dan medias entre conjuntos. Sin esos dos, S1 gana en 19<!--@f5_extra:S1/sin_extremos/gana--> de 21<!--@f5_extra:S1/sin_extremos/n-->.
