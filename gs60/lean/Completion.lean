import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Linarith

/-! Elementary parts of the four-row proof. Inputs about the actual arrays
are checked separately by certificate.py. -/
namespace Golden.Completion
open Finset

theorem majority (a b c : ℤ)
    (ha : 0 ≤ a ∧ a ≤ 1) (hb : 0 ≤ b ∧ b ≤ 1) (hc : 0 ≤ c ∧ c ≤ 1) :
    let v : ℤ := if a+b+c ≥ 2 then 1 else 0
    (0 ≤ a+b-v ∧ a+b-v ≤ 1) ∧ (0 ≤ a+c-v ∧ a+c-v ≤ 1) ∧
    (0 ≤ b+c-v ∧ b+c-v ≤ 1) := by
  dsimp
  split <;> omega

theorem multiplier (m u h : ℕ) (hodd : m % 2 = 1)
    (hlo : m*u ≤ h) (hhi : h < 3*u) : m = 1 := by
  have hm : m < 3 := by
    by_contra! h'
    have := Nat.mul_le_mul_right u h'
    omega
  omega

-- The kernel of the transpose of the residual matrix is a binary progression.
theorem carries (s t u v : ℤ) (h₁ : 2*u-v = 0)
    (h₂ : -2*s-t+u = 0) (h₃ : -2*t+u = 0) :
    t = 2*s ∧ u = 4*s ∧ v = 8*s := by
  omega

-- After centering, each binary row times c has magnitude at most half
-- the sum of the absolute cofactors.
theorem dotBound {n : ℕ} (c y : Fin n → ℤ) (hc : ∑ i, c i = 0)
    (hy : ∀ i, y i = 0 ∨ y i = 1) :
    2 * |∑ i, y i * c i| ≤ ∑ i, |c i| := by
  have bound (s : ℤ) (hs : s = 1 ∨ s = -1) :
      s * (2 * ∑ i, y i * c i) ≤ ∑ i, |c i| := by
    calc
      _ = ∑ i, s * (2 * (y i * c i) - c i) := by
        rw [← Finset.mul_sum, Finset.sum_sub_distrib, ← Finset.mul_sum, hc, sub_zero]
      _ ≤ _ := by
        apply Finset.sum_le_sum
        intro i _
        have hp := le_abs_self (c i)
        have hn := neg_le_abs (c i)
        rcases hy i with h|h <;> rcases hs with hs|hs <;> rw [h,hs] <;> linarith
  have h := bound 1 (by simp)
  have k := bound (-1) (by simp)
  rcases le_total 0 (∑ i, y i * c i) with hh|hh
  · rw [abs_of_nonneg hh]
    linarith
  · rw [abs_of_nonpos hh]
    linarith

theorem lastFour (S a b c d : ℤ) (ha : |a| ≤ S) (hb : |b| ≤ S)
    (hc : |c| ≤ S) (hd : |d| ≤ S) : |a + 2*b + 4*c + 8*d| ≤ 15*S := by
  rw [abs_le] at *
  omega

end Golden.Completion
#print axioms Golden.Completion.majority
#print axioms Golden.Completion.multiplier
#print axioms Golden.Completion.carries
#print axioms Golden.Completion.dotBound
#print axioms Golden.Completion.lastFour
