import Mathlib

/-! # El ruido propio de cada modelo paga un dividendo al promediar -/

namespace AutomlOverfit

open Finset

/-- Cota inferior cuadrática de la exponencial, válida a la izquierda hasta `-M`. -/
theorem exp_cota (M x : ℝ) (hM : 0 ≤ M) (hx : -M ≤ x) :
    1 + x + x ^ 2 / (2 * (1 + M)) ≤ Real.exp x := by
  rcases le_total 0 x with h | h
  · have h1 := Real.quadratic_le_exp_of_nonneg h
    have h2 : x ^ 2 / (2 * (1 + M)) ≤ x ^ 2 / 2 :=
      div_le_div_of_nonneg_left (sq_nonneg x) (by norm_num) (by linarith)
    linarith
  · obtain ⟨t, rfl⟩ : ∃ t, x = -t := ⟨-x, by ring⟩
    have ht : 0 ≤ t := by linarith
    have htM : t ≤ M := by linarith
    have h2 : (-t) ^ 2 / (2 * (1 + M)) ≤ t ^ 2 / (2 * (1 + t)) := by
      rw [neg_sq]
      exact div_le_div_of_nonneg_left (sq_nonneg t) (by linarith) (by linarith)
    -- g t = 2 (1 + t) exp (-t) - (2 - t²) ≥ 0
    have key : 2 - t ^ 2 ≤ 2 * (1 + t) * Real.exp (-t) := by
      have hd : ∀ s : ℝ, HasDerivAt (fun s => 2 * (1 + s) * Real.exp (-s) - (2 - s ^ 2)) (2 * s * (1 - Real.exp (-s))) s := by
        intro s
        have h1 : HasDerivAt (fun s : ℝ => Real.exp (-s)) (Real.exp (-s) * (-1)) s := (hasDerivAt_neg s).exp
        have h3 : HasDerivAt (fun s : ℝ => 2 * (1 + s)) 2 s := by
          simpa using ((hasDerivAt_id s).const_add 1).const_mul 2
        have h4 : HasDerivAt (fun s : ℝ => 2 - s ^ 2) (-(2 * s)) s := by
          simpa using (hasDerivAt_pow 2 s).const_sub 2
        convert (h3.mul h1).sub h4 using 1
        ring
      have hm : MonotoneOn (fun s : ℝ => 2 * (1 + s) * Real.exp (-s) - (2 - s ^ 2)) (Set.Ici 0) := by
        refine monotoneOn_of_deriv_nonneg (convex_Ici 0) (fun s _ => (hd s).continuousAt.continuousWithinAt)
          (fun s _ => (hd s).differentiableAt.differentiableWithinAt) fun s hs => ?_
        rw [interior_Ici, Set.mem_Ioi] at hs
        rw [(hd s).deriv]
        have : Real.exp (-s) ≤ 1 := Real.exp_le_one_iff.mpr (by linarith)
        exact mul_nonneg (by linarith) (by linarith)
      have := hm (Set.mem_Ici.mpr le_rfl) (Set.mem_Ici.mpr ht) ht
      norm_num at this
      linarith
    have h3 : 1 - t + t ^ 2 / (2 * (1 + t)) ≤ Real.exp (-t) := by
      have h5 : (0 : ℝ) < 2 * (1 + t) := by linarith
      have : 1 - t + t ^ 2 / (2 * (1 + t)) = (2 - t ^ 2) / (2 * (1 + t)) := by field_simp; ring
      rw [this, div_le_iff₀ h5]
      linarith
    linarith

/-- **Dividendo logarítmico.** La pérdida logarítmica de la mezcla baja, respecto a la media de las pérdidas, al menos
`log (1 + V / (2 (1 + M)))`, donde `V` es la varianza de las pérdidas entre modelos en esa fila y `M` acota cuánto pasan de la media. -/
theorem dividendo_log {ι : Type*} (s : Finset ι) (w l : ι → ℝ) (M : ℝ) (hw : ∀ i ∈ s, 0 ≤ w i) (h1 : ∑ i ∈ s, w i = 1)
    (hM : 0 ≤ M) (hl : ∀ i ∈ s, l i - ∑ j ∈ s, w j * l j ≤ M) :
    -Real.log (∑ i ∈ s, w i * Real.exp (-l i)) ≤
      (∑ i ∈ s, w i * l i) - Real.log (1 + (∑ i ∈ s, w i * (l i - ∑ j ∈ s, w j * l j) ^ 2) / (2 * (1 + M))) := by
  set a := ∑ j ∈ s, w j * l j with ha
  set V := ∑ i ∈ s, w i * (l i - a) ^ 2 with hV
  have hV0 : 0 ≤ V := sum_nonneg fun i hi => mul_nonneg (hw i hi) (sq_nonneg _)
  have hpos : 0 < 1 + V / (2 * (1 + M)) := by positivity
  have hb : 1 + V / (2 * (1 + M)) ≤ ∑ i ∈ s, w i * Real.exp (a - l i) := by
    have : ∑ i ∈ s, w i * (1 + (a - l i) + (a - l i) ^ 2 / (2 * (1 + M))) = 1 + V / (2 * (1 + M)) := by
      have e1 : ∀ i ∈ s, w i * (1 + (a - l i) + (a - l i) ^ 2 / (2 * (1 + M))) =
          w i + (w i * a - w i * l i) + w i * (l i - a) ^ 2 / (2 * (1 + M)) := fun i _ => by ring
      rw [sum_congr rfl e1, sum_add_distrib, sum_add_distrib, sum_sub_distrib, ← sum_mul, h1, ← ha, ← sum_div]
      ring
    rw [← this]
    exact sum_le_sum fun i hi => mul_le_mul_of_nonneg_left (exp_cota M _ hM (by linarith [hl i hi])) (hw i hi)
  have he : ∑ i ∈ s, w i * Real.exp (a - l i) = Real.exp a * ∑ i ∈ s, w i * Real.exp (-l i) := by
    rw [mul_sum]
    exact sum_congr rfl fun i _ => by rw [sub_eq_add_neg, Real.exp_add]; ring
  have hsp : 0 < ∑ i ∈ s, w i * Real.exp (-l i) := by
    have := hpos.trans_le (hb.trans_eq he)
    exact (mul_pos_iff_of_pos_left (Real.exp_pos a)).mp this
  have := Real.log_le_log hpos (hb.trans_eq he)
  rw [Real.log_mul (Real.exp_pos a).ne' hsp.ne', Real.log_exp] at this
  linarith

/-- **Rescate.** Si la búsqueda cambia un modelo por otro peor en `Δ ≤ z √(v/m)` y su mezcla a medias tiene un dividendo de al menos `κ v`,
la mezcla no es peor que el modelo que se abandonó en cuanto `z ≤ 2 κ √(m v)`. -/
theorem rescate (R Δ v m z κ D : ℝ) (hv : 0 ≤ v) (hm : 0 < m) (hΔ : Δ ≤ z * √(v / m)) (hD : κ * v ≤ D)
    (hz : z ≤ 2 * κ * √(m * v)) : R + Δ / 2 - D ≤ R := by
  have h1 : √(m * v) * √(v / m) = v := by
    rw [← Real.sqrt_mul (by positivity), show m * v * (v / m) = v ^ 2 by field_simp; ring, Real.sqrt_sq hv]
  have h2 : z * √(v / m) ≤ 2 * κ * √(m * v) * √(v / m) := mul_le_mul_of_nonneg_right hz (Real.sqrt_nonneg _)
  have h3 : 2 * κ * √(m * v) * √(v / m) = 2 * κ * v := by rw [mul_assoc (2 * κ), h1]
  linarith

end AutomlOverfit
