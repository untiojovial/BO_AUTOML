import Mathlib

/-! # Riesgo del elegido tras `T` pruebas al azar sobre una reserva finita

`S k` es la probabilidad de que una configuración puntúe igual o peor que la `k`-ésima mejor (`S 0 = 1`, `S n = 0`),
y `h k` el riesgo verdadero medio de la que ocupa el puesto `k`. La `k`-ésima gana con probabilidad `S k ^ T - S (k+1) ^ T`. -/

namespace AutomlOverfit

open Finset

/-- Riesgo esperado del elegido tras `T` pruebas. -/
def riesgo (n : ℕ) (h S : ℕ → ℝ) (T : ℕ) : ℝ :=
  ∑ k ∈ range n, h k * (S k ^ T - S (k + 1) ^ T)

/-- Suma por partes. -/
theorem suma_por_partes (n : ℕ) (h a : ℕ → ℝ) :
    ∑ k ∈ range n, h k * (a k - a (k + 1)) =
      h 0 * a 0 - h n * a n + ∑ k ∈ range n, (h (k + 1) - h k) * a (k + 1) := by
  induction n with
  | zero => simp
  | succ n ih => rw [sum_range_succ, ih, sum_range_succ]; ring

/-- La curva es una suma de exponenciales en `T` cuyos coeficientes son los incrementos de `h`. -/
theorem riesgo_eq (n : ℕ) (h S : ℕ → ℝ) (T : ℕ) (hT : T ≠ 0) (h0 : S 0 = 1) (hn : S n = 0) :
    riesgo n h S T = h 0 + ∑ k ∈ range n, (h (k + 1) - h k) * S (k + 1) ^ T := by
  unfold riesgo
  rw [suma_por_partes n h (fun k => S k ^ T)]
  simp [h0, hn, hT]

/-- Si puntuar mejor implica ser mejor en media (`h` creciente), buscar más nunca empeora al elegido. -/
theorem sin_overtuning (n : ℕ) (h S : ℕ → ℝ) (T : ℕ) (hT : T ≠ 0) (h0 : S 0 = 1) (hn : S n = 0)
    (hS0 : ∀ k, 0 ≤ S k) (hS1 : ∀ k, S k ≤ 1) (hh : Monotone h) :
    riesgo n h S (T + 1) ≤ riesgo n h S T := by
  rw [riesgo_eq n h S T hT h0 hn, riesgo_eq n h S (T + 1) (Nat.succ_ne_zero T) h0 hn]
  refine add_le_add_left (sum_le_sum fun k _ => ?_) _
  exact mul_le_mul_of_nonneg_left (pow_le_pow_of_le_one (hS0 _) (hS1 _) (Nat.le_succ T)) (sub_nonneg.mpr (hh (Nat.le_succ k)))

/-- Testigo exacto de curva en U: tres configuraciones, la mejor puntuada es la peor de verdad. -/
theorem testigo_en_U :
    let S : ℕ → ℝ := fun k => if k = 0 then 1 else if k = 1 then 9 / 10 else if k = 2 then 1 / 2 else 0
    let h : ℕ → ℝ := fun k => if k = 0 then 1 else if k = 1 then 0 else 1
    riesgo 3 h S 3 < riesgo 3 h S 1 ∧ riesgo 3 h S 3 < riesgo 3 h S 20 := by
  simp only [riesgo, sum_range_succ, sum_range_zero]
  norm_num

end AutomlOverfit
