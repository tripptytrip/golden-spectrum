import Mathlib.Algebra.Order.Ring.Abs
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Supporting identities for GS62. Array checks and linear algebra are separate. -/
namespace Golden.Orientation
open Finset

theorem multiplier (m u h : ℕ) (odd : m % 2 = 1) (unit3 : m % 3 ≠ 0)
    (lo : m*u ≤ h) (hi : h < 5*u) : m = 1 := by
  have hm : m < 5 := by
    by_contra! bad
    have := Nat.mul_le_mul_right u bad
    omega
  omega

theorem majority (a b c : ℤ) (ha : 0 ≤ a ∧ a ≤ 1)
    (hb : 0 ≤ b ∧ b ≤ 1) (hc : 0 ≤ c ∧ c ≤ 1) :
    let v : ℤ := if a+b+c ≥ 2 then 1 else 0
    (0 ≤ a+b-v ∧ a+b-v ≤ 1) ∧ (0 ≤ a+c-v ∧ a+c-v ≤ 1) ∧
    (0 ≤ b+c-v ∧ b+c-v ≤ 1) := by
  dsimp
  split <;> omega

theorem digits {n : ℕ} (k a b c d : Fin n → ℤ) :
    ∑ j, k j * (a j + 2*b j + 4*c j + 8*d j) =
      (∑ j, k j*a j) + 2*(∑ j, k j*b j) +
      4*(∑ j, k j*c j) + 8*(∑ j, k j*d j) := by
  simp only [Finset.mul_sum, ← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro i _
  ring

-- Binary row bounds require no zero sum of k.
theorem rowBound {n : ℕ} (k y : Fin n → ℤ) (s : ℤ)
    (hy : ∀ j, y j = 0 ∨ y j = 1)
    (p : ∑ j, max (k j) 0 ≤ s) (q : ∑ j, max (-k j) 0 ≤ s) :
    |∑ j, y j*k j| ≤ s := by
  rw [abs_le]
  constructor
  · have h : -(∑ j, y j*k j) ≤ s := by
      rw [← Finset.sum_neg_distrib]
      refine le_trans (Finset.sum_le_sum ?_) q
      intro j _
      rcases hy j with h|h <;> rw [h] <;> simp
    omega
  · refine le_trans (Finset.sum_le_sum ?_) p
    intro j _
    rcases hy j with h|h <;> rw [h] <;> simp

theorem weightBound (w y : Fin 4 → ℤ) (s : ℤ) (hs : 0 ≤ s)
    (hy : ∀ i, |y i| ≤ s) (hw : ∑ i, |w i| ≤ 18) :
    |∑ i, w i * y i| ≤ 18*s := by
  calc
    _ ≤ ∑ i, |w i * y i| := Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ i, |w i| * s := by
      apply Finset.sum_le_sum
      intro i _
      rw [abs_mul]
      exact mul_le_mul_of_nonneg_left (hy i) (abs_nonneg _)
    _ = (∑ i, |w i|)*s := (Finset.sum_mul _ _ _).symm
    _ ≤ _ := mul_le_mul_of_nonneg_right hw hs

end Golden.Orientation
#print axioms Golden.Orientation.multiplier
#print axioms Golden.Orientation.majority
#print axioms Golden.Orientation.digits
#print axioms Golden.Orientation.rowBound
#print axioms Golden.Orientation.weightBound
