import Mathlib.Basic.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith

/-! Scalar and finite-sum parts of GS61. The certificate for the particular
    matrix and the two uses of the triangle inequality are separate. -/
namespace Golden.Separation
open Finset

-- The integer determinant must equal the target up to sign.
theorem exactTarget (n a : ℤ) (hn : 0 < n) (ha : 0 < a)
    (hdiv : n ∣ a) (small : a < 2*n) : a = n := by
  obtain ⟨m,hm⟩ := hdiv
  have h₁ : 0 < m := by
    by_contra h
    have : m ≤ 0 := by omega
    nlinarith
  have h₂ : m < 2 := by
    by_contra h
    have : 2 ≤ m := by omega
    nlinarith
  have : m = 1 := by omega
  rw [this,mul_one] at hm
  exact hm

-- The per-coordinate quadratic is bounded by an affine function of loss.
theorem envelope (t r a : ℝ) (lo : 0 ≤ t) (hi : t ≤ 9)
    (slope : 9 ≤ 2*r + 5500*a) :
    (t-r)^2 ≤ r^2 + 5500*(a*t) := by
  nlinarith [mul_nonneg lo (sub_nonneg.mpr hi),
             mul_le_mul_of_nonneg_right slope lo]

theorem envelopeSum {n : ℕ} (t r a : Fin n → ℝ)
    (lo : ∀ i, 0 ≤ t i) (hi : ∀ i, t i ≤ 9)
    (slope : ∀ i, 9 ≤ 2*r i + 5500*a i) :
    ∑ i, (t i-r i)^2 ≤ ∑ i, (r i)^2 + 5500 * ∑ i, a i*t i := by
  rw [Finset.mul_sum, ← Finset.sum_add_distrib]
  apply Finset.sum_le_sum
  intro i _
  exact envelope _ _ _ (lo i) (hi i) (slope i)

-- V is the norm before the permutation of sign changes. T and B are the
-- norms of the two parts of the input vector. L is the resulting norm.
theorem normBound (V T B L : ℝ) (hV : 0 ≤ V) (hT : 0 ≤ T)
    (size : V^2 = 99*(T^2+B^2)) (tri : V-T ≤ L) :
    78*T^2 + 91*B^2 ≤ L^2 := by
  have h : T ≤ V := by nlinarith [sq_nonneg B]
  have h₁ : (V-T)^2 ≤ L^2 := by
    nlinarith [mul_nonneg (sub_nonneg.mpr tri) (show 0 ≤ L+(V-T) by linarith)]
  nlinarith [sq_nonneg (V-13*T), sq_nonneg T, sq_nonneg B]

-- Nearest-integer distances give a lower bound on both parts.
theorem weighted (u v t b l : ℝ) (hu : u ≤ t^2) (hv : v ≤ b^2)
    (h : 78*t^2+91*b^2 ≤ l^2) (lo : 2670 < 78*u+91*v) :
    2670 < l^2 := by
  linarith

theorem excludes (d e l : ℝ) (hd : 0 ≤ d) (he : 0 ≤ e) (hl : 0 ≤ l)
    (cap : d^2 < 2575) (error : 100*e^2 < 1)
    (lower : 2670 < l^2) (triangle : l ≤ d+e) : False := by
  have h₁ : d < 51 := by nlinarith
  have h₂ : 10*e < 1 := by nlinarith
  have h₃ : 2*l > 103 := by nlinarith
  linarith

end Golden.Separation
#print axioms Golden.Separation.exactTarget
#print axioms Golden.Separation.envelope
#print axioms Golden.Separation.envelopeSum
#print axioms Golden.Separation.normBound
#print axioms Golden.Separation.weighted
#print axioms Golden.Separation.excludes
