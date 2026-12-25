import Mathlib

/-! # Mezclas convexas: descomposición de la ambigüedad, techo de diversidad y calibración -/

namespace AutomlOverfit

open Finset

/-- Descomposición de la ambigüedad (Krogh y Vedelsby) para una media ponderada. -/
theorem ambiguedad {ι : Type*} (s : Finset ι) (w f : ι → ℝ) (y : ℝ) (h1 : ∑ i ∈ s, w i = 1) :
    ((∑ i ∈ s, w i * f i) - y) ^ 2 =
      ∑ i ∈ s, w i * (f i - y) ^ 2 - (∑ i ∈ s, ∑ j ∈ s, w i * w j * (f i - f j) ^ 2) / 2 := by
  have e1 : ∑ i ∈ s, w i * (f i - y) ^ 2 = ∑ i ∈ s, w i * f i ^ 2 - 2 * y * ∑ i ∈ s, w i * f i + y ^ 2 := by
    have : ∀ i ∈ s, w i * (f i - y) ^ 2 = w i * f i ^ 2 - 2 * y * (w i * f i) + w i * y ^ 2 := fun i _ => by ring
    rw [sum_congr rfl this, sum_add_distrib, sum_sub_distrib, ← mul_sum, ← sum_mul, h1, one_mul]
  have e2 : ∑ i ∈ s, ∑ j ∈ s, w i * w j * (f i - f j) ^ 2 =
      2 * ∑ i ∈ s, w i * f i ^ 2 - 2 * (∑ i ∈ s, w i * f i) ^ 2 := by
    have : ∀ i ∈ s, ∑ j ∈ s, w i * w j * (f i - f j) ^ 2 =
        w i * f i ^ 2 - 2 * (∑ j ∈ s, w j * f j) * (w i * f i) + w i * ∑ j ∈ s, w j * f j ^ 2 := fun i _ => by
      have h : ∀ j ∈ s, w i * w j * (f i - f j) ^ 2 =
          w i * f i ^ 2 * w j - 2 * (w i * f i) * (w j * f j) + w i * (w j * f j ^ 2) := fun j _ => by ring
      rw [sum_congr rfl h, sum_add_distrib, sum_sub_distrib, ← mul_sum, ← mul_sum, ← mul_sum, h1]; ring
    rw [sum_congr rfl this, sum_add_distrib, sum_sub_distrib, ← mul_sum, ← sum_mul, h1]; ring
  rw [e1, e2]; ring

/-- **Techo de diversidad.** Con varianzas de al menos `σ²` y covarianzas de al menos `ρ σ²`, ninguna mezcla convexa de `N` modelos
baja la varianza de `σ² (ρ + (1 - ρ) / N)`. -/
theorem techo_diversidad {ι : Type*} [DecidableEq ι] (s : Finset ι) (w : ι → ℝ) (C : ι → ι → ℝ) (σ2 ρ : ℝ)
    (hw : ∀ i ∈ s, 0 ≤ w i) (h1 : ∑ i ∈ s, w i = 1) (hσ : 0 ≤ σ2) (hρ : ρ ≤ 1)
    (hd : ∀ i ∈ s, σ2 ≤ C i i) (ho : ∀ i ∈ s, ∀ j ∈ s, i ≠ j → ρ * σ2 ≤ C i j) :
    σ2 * (ρ + (1 - ρ) / #s) ≤ ∑ i ∈ s, ∑ j ∈ s, w i * w j * C i j := by
  have hne : s.Nonempty := by
    rcases s.eq_empty_or_nonempty with h | h
    · simp [h] at h1
    · exact h
  have hN : (0 : ℝ) < #s := by exact_mod_cast hne.card_pos
  have hcs : 1 / (#s : ℝ) ≤ ∑ i ∈ s, w i ^ 2 := by
    have := sq_sum_le_card_mul_sum_sq (s := s) (f := w)
    rw [h1] at this
    rw [div_le_iff₀ hN]; linarith
  have hb : ∑ i ∈ s, ∑ j ∈ s, w i * w j * (ρ * σ2 + if i = j then (1 - ρ) * σ2 else 0) ≤
      ∑ i ∈ s, ∑ j ∈ s, w i * w j * C i j := by
    refine sum_le_sum fun i hi => sum_le_sum fun j hj => mul_le_mul_of_nonneg_left ?_ (mul_nonneg (hw i hi) (hw j hj))
    split_ifs with h
    · subst h; linarith [hd i hi]
    · linarith [ho i hi j hj h]
  have he : ∑ i ∈ s, ∑ j ∈ s, w i * w j * (ρ * σ2 + if i = j then (1 - ρ) * σ2 else 0) =
      ρ * σ2 + (1 - ρ) * σ2 * ∑ i ∈ s, w i ^ 2 := by
    have : ∀ i ∈ s, ∑ j ∈ s, w i * w j * (ρ * σ2 + if i = j then (1 - ρ) * σ2 else 0) =
        w i * (ρ * σ2) + (1 - ρ) * σ2 * w i ^ 2 := fun i hi => by
      simp only [mul_add, mul_ite, mul_zero, sum_add_distrib, sum_ite_eq, hi, if_true]
      rw [← sum_mul, ← mul_sum, h1]; ring
    rw [sum_congr rfl this, sum_add_distrib, ← sum_mul, ← mul_sum, h1, one_mul]
  calc σ2 * (ρ + (1 - ρ) / #s) = ρ * σ2 + (1 - ρ) * σ2 * (1 / #s) := by ring
    _ ≤ ρ * σ2 + (1 - ρ) * σ2 * ∑ i ∈ s, w i ^ 2 :=
        add_le_add_left (mul_le_mul_of_nonneg_left hcs (mul_nonneg (by linarith) hσ)) _
    _ = _ := he.symm
    _ ≤ _ := hb

/-- La pérdida logarítmica de una mezcla no supera la media de las pérdidas. -/
theorem mezcla_log {ι : Type*} (s : Finset ι) (w p : ι → ℝ) (hw : ∀ i ∈ s, 0 ≤ w i) (h1 : ∑ i ∈ s, w i = 1)
    (hp : ∀ i ∈ s, 0 < p i) : -Real.log (∑ i ∈ s, w i * p i) ≤ ∑ i ∈ s, w i * -Real.log (p i) := by
  have := strictConcaveOn_log_Ioi.concaveOn.le_map_sum hw h1 hp
  simp only [smul_eq_mul] at this
  simp only [mul_neg, sum_neg_distrib]
  linarith

/-- **Promediar no conserva la calibración.** `y = x₁ ∧ x₂` con cuatro casos equiprobables: `x₁/2` y `x₂/2` están calibrados
(la media de `y` donde predicen 1/2 es 1/2), pero su media vale 1/2 solo donde `y = 1`. -/
theorem promedio_no_calibrado :
    let y : Bool × Bool → ℚ := fun x => if x.1 && x.2 then 1 else 0
    let f : Bool × Bool → ℚ := fun x => if x.1 then 1 / 2 else 0
    let g : Bool × Bool → ℚ := fun x => if x.2 then 1 / 2 else 0
    let calibrado := fun q : Bool × Bool → ℚ => ∀ x, ∑ z with q z = q x, (y z - q z) = 0
    calibrado f ∧ calibrado g ∧ ¬calibrado fun x => (f x + g x) / 2 := by
  decide +kernel

/-- Con pesos sin restringir la mezcla deja de ser una probabilidad. -/
theorem stacking_sin_restringir : (2 : ℚ) * (9 / 10) + (-1) * (2 / 10) = 8 / 5 ∧ (1 : ℚ) < 8 / 5 := by norm_num

end AutomlOverfit
