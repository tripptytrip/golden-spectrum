import Mathlib.Algebra.Order.Ring.Abs
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Local steps of GS63. Cube faces use integer coefficients after clearing denominators. -/
namespace Golden.Seven

def hit (d x : ℤ) : Prop := x = d ∨ x = -d

theorem threeCorners (d t a b : ℤ) (ha : a ≠ 0) (hb : b ≠ 0)
    (p : hit d (t+a+b)) (q : hit d (t+a-b)) (r : hit d (t-a+b)) :
    hit d a ∧ hit d b ∧ hit d t ∧ ¬ hit d (t-a-b) := by
  unfold hit at *
  omega

theorem edge (n u e : ℤ) (hu : 3*u ≤ n) (hn : 300+3*e < n) :
    100 < n - 2*u - e := by
  omega

theorem boxTerm (x a b w : ℤ) (lo : a ≤ x) (hi : x ≤ b) (h : 0 ≤ w) :
    0 ≤ w * ((x-a)*(b-x)) :=
  mul_nonneg h (mul_nonneg (sub_nonneg.mpr lo) (sub_nonneg.mpr hi))

theorem integerTerm (z : ℤ) : 0 ≤ z*(z+1) ∧ 0 ≤ z*(z-1) := by
  rcases lt_trichotomy z 0 with h | h | h
  · exact ⟨mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega),
           mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)⟩
  · subst z
    simp
  · exact ⟨mul_nonneg (by omega) (by omega), mul_nonneg (by omega) (by omega)⟩

theorem relax (a b c v k : ℤ) (h : a+b+c-6 ≤ 2*v) (hk : k ≤ 0) :
    2*k*v ≤ k*(a+b+c-6) := by
  have t := mul_le_mul_of_nonpos_left h hk
  linarith

theorem fold (x m : ℤ) :
    x*(2*m-25) = 25*|x| - 2*|x| *(if 0 ≤ x then 25-m else m) := by
  split
  next h => rw [abs_of_nonneg h]; ring
  next h => rw [abs_of_neg (by omega : x < 0)]; ring

theorem diagonalPair (x y w : ℤ) (h : 0 ≤ w) :
    0 ≤ w*x^2 + w*y^2 + 2*w*x*y := by
  have t := mul_nonneg h (sq_nonneg (x+y))
  linarith

end Golden.Seven
#print axioms Golden.Seven.threeCorners
#print axioms Golden.Seven.edge
#print axioms Golden.Seven.boxTerm
#print axioms Golden.Seven.integerTerm
#print axioms Golden.Seven.relax
#print axioms Golden.Seven.fold
#print axioms Golden.Seven.diagonalPair
