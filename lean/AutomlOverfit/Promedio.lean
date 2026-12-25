import Mathlib

/-! # Cuántas de las mejores conviene promediar

`e i` es la media del `i`-ésimo mejor estadístico de orden (desde `i = 0`), `B ≥ 0` la pendiente de la regresión del riesgo
sobre la puntuación y `δ` el dividendo de diversidad. El riesgo de promediar las `k` mejores, salvo constantes, es `coste`. -/

namespace AutomlOverfit

open Finset

noncomputable def coste (B δ : ℝ) (e : ℕ → ℝ) (k : ℕ) : ℝ :=
  -B * (∑ i ∈ range k, e i) / k - (1 - 1 / k) * δ

/-- Espaciamientos normalizados acumulados. -/
def espaciado (e : ℕ → ℝ) (k : ℕ) : ℝ := ∑ i ∈ range k, (e i - e k)

theorem espaciado_succ (e : ℕ → ℝ) (k : ℕ) :
    espaciado e (k + 1) = espaciado e k + (k + 1) * (e k - e (k + 1)) := by
  unfold espaciado
  simp only [sum_sub_distrib, sum_const, card_range, nsmul_eq_mul, sum_range_succ]
  push_cast
  ring

theorem espaciado_monotone (e : ℕ → ℝ) (he : Antitone e) : Monotone (espaciado e) := by
  refine monotone_nat_of_le_succ fun k => ?_
  rw [espaciado_succ]
  have := he (Nat.le_succ k)
  nlinarith [mul_nonneg (by positivity : (0 : ℝ) ≤ k + 1) (sub_nonneg.mpr this)]

/-- Añadir una más compensa exactamente mientras `B * espaciado e k ≤ δ`. -/
theorem coste_succ_sub (B δ : ℝ) (e : ℕ → ℝ) (k : ℕ) (hk : 0 < k) :
    coste B δ e (k + 1) - coste B δ e k = (B * espaciado e k - δ) / (k * (k + 1)) := by
  have h1 : (k : ℝ) ≠ 0 := by positivity
  have h2 : (k : ℝ) + 1 ≠ 0 := by positivity
  unfold coste espaciado
  simp only [sum_sub_distrib, sum_const, card_range, nsmul_eq_mul, sum_range_succ]
  push_cast
  field_simp
  ring

/-- **Regla exacta.** El óptimo es el primer `k` cuyo espaciamiento acumulado, por `B`, alcanza el dividendo `δ`. -/
theorem k_optimo (B δ : ℝ) (e : ℕ → ℝ) (hB : 0 ≤ B) (he : Antitone e) (k₀ : ℕ) (h0 : 0 < k₀)
    (antes : ∀ k, 0 < k → k < k₀ → B * espaciado e k ≤ δ) (alcanza : δ ≤ B * espaciado e k₀) :
    ∀ k, 0 < k → coste B δ e k₀ ≤ coste B δ e k := by
  have baja : ∀ k, 0 < k → k < k₀ → coste B δ e (k + 1) ≤ coste B δ e k := fun k hk hlt => by
    have := coste_succ_sub B δ e k hk
    have h3 : (B * espaciado e k - δ) / (k * (k + 1)) ≤ 0 :=
      div_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr (antes k hk hlt)) (by positivity)
    linarith
  have sube : ∀ k, k₀ ≤ k → coste B δ e k ≤ coste B δ e (k + 1) := fun k hk => by
    have := coste_succ_sub B δ e k (h0.trans_le hk)
    have h3 : 0 ≤ (B * espaciado e k - δ) / (k * (k + 1)) :=
      div_nonneg (sub_nonneg.mpr (alcanza.trans
        (mul_le_mul_of_nonneg_left (espaciado_monotone e he hk) hB))) (by positivity)
    linarith
  intro k hk
  rcases le_total k₀ k with h | h
  · induction k, h using Nat.le_induction with
    | base => exact le_rfl
    | succ n hn ih => exact (ih (h0.trans_le hn)).trans (sube n hn)
  · have aux : ∀ d k, 0 < k → k + d = k₀ → coste B δ e k₀ ≤ coste B δ e k := by
      intro d
      induction d with
      | zero => rintro k - rfl; exact le_rfl
      | succ d ih => exact fun k hk hd => (ih (k + 1) (Nat.succ_pos k) (by omega)).trans (baja k hk (by omega))
    exact aux (k₀ - k) k hk (by omega)

/-- Con cola exponencial (`espaciado e k = β k`) el óptimo es `⌊δ / (B β)⌋ + 1`. -/
theorem k_optimo_exponencial (B δ β : ℝ) (e : ℕ → ℝ) (hB : 0 < B) (hβ : 0 < β) (hδ : 0 ≤ δ) (he : Antitone e)
    (hD : ∀ k, espaciado e k = β * k) :
    ∀ k, 0 < k → coste B δ e (⌊δ / (B * β)⌋₊ + 1) ≤ coste B δ e k := by
  have hp : 0 < B * β := mul_pos hB hβ
  refine k_optimo B δ e hB.le he _ (Nat.succ_pos _) (fun k _ hk => ?_) ?_
  · have : (k : ℝ) ≤ δ / (B * β) := (Nat.cast_le.mpr (Nat.lt_succ_iff.mp hk)).trans (Nat.floor_le (by positivity))
    rw [le_div_iff₀ hp] at this
    rw [hD]; linarith
  · have := (Nat.lt_floor_add_one (δ / (B * β))).le
    rw [div_le_iff₀ hp] at this
    rw [hD]; push_cast; linarith

end AutomlOverfit
