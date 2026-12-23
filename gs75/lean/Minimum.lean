import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

/-! GS75. Arithmetic inside the geometric proofs. The finite search, the
incidence arguments and the minimax algorithm are outside this file. -/
namespace Golden.Minimum

-- extra counts the cells beyond the first two in each heavy row.
theorem profiles (blank single heavy extra : ℕ) (count : blank + single + heavy = 13)
    (light : blank + single ≤ 7) (zero : blank ≤ 1)
    (cells : single + 2*heavy + extra = 19) :
    (blank = 1 ∧ single = 5 ∧ heavy = 7 ∧ extra = 0) ∨
    (blank = 0 ∧ single = 7 ∧ heavy = 6 ∧ extra = 0) ∨
    (blank = 1 ∧ single = 6 ∧ heavy = 6 ∧ extra = 1) := by
  omega

-- A vertex on exactly two secants, with a and b further points.
theorem two_secants (a b : ℕ) (ha : 1 ≤ a) (hb : 1 ≤ b) :
    3*(a+b) ≤ (a+1)+(b+1)+2*a*b := by
  nlinarith [Nat.sub_add_cancel ha, Nat.sub_add_cancel hb,
    Nat.zero_le ((a-1)*(b-1)), show a*b=(a-1)*(b-1)+(a-1)+(b-1)+1 by
      conv => lhs; rw [← Nat.sub_add_cancel ha, ← Nat.sub_add_cancel hb]
      ring]

-- t counts tangents, s secants and d disjoint lines of the old plane.
theorem changed (q s d t I : ℕ) (lines : t+s+d = q*q+q+1)
    (incidence : t+I = (q+1)*(q+1)) (rich : 3*q ≤ I) :
    2*q ≤ s+d := by
  nlinarith

-- Missing one line can hide one of the 2q changed tests.
theorem fixed_minimum (q n perRow : ℕ) (order : n=q*q+q)
    (safe : n < perRow + (2*q-1)) (hq : 2 ≤ q) :
    n * (q*q-q+2) ≤ n * perRow := by
  apply Nat.mul_le_mul_left
  have square : q ≤ q*q := by nlinarith
  omega

-- The remaining binary branch depth has to cover the point labellings.
theorem depth (d : ℕ) (leaves : 1108800 ≤ 2^d) : 30 ≤ d+9 := by
  by_contra! h
  have small : d ≤ 20 := by omega
  have upper : (2 : ℕ)^d ≤ 2^20 := Nat.pow_le_pow_right (by decide) small
  omega

#print axioms Golden.Minimum.profiles
#print axioms Golden.Minimum.two_secants
#print axioms Golden.Minimum.changed
#print axioms Golden.Minimum.fixed_minimum
#print axioms Golden.Minimum.depth
end Golden.Minimum
