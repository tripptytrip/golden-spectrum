import Mathlib.Algebra.Field.Basic
import Mathlib.Tactic.Ring

/-! GS74. Local algebraic implications of the observed incidences.
The geometric constructions providing the hypotheses are in the paper. -/
namespace Golden.Incidence
variable {K : Type*} [Field K]

-- A two-coordinate probe distinguishes projective ratios.
theorem ratio_test (x y t : K) (hx : x ≠ 0) :
    y - t*x = 0 ↔ y/x = t := by
  rw [sub_eq_zero, div_eq_iff hx]

-- A complete triple of axis levels forces a single multiplicative map
-- after normalising at 1. The levels may be taken in the unit group.
theorem triangle {G : Type*} [CommGroup G] (a b c : G → G)
    (cover : ∀ x y, c (x*y) = a x * b y) (u : a 1 = 1) (v : b 1 = 1) :
    a = c ∧ b = c ∧ ∀ x y, c (x*y) = c x * c y := by
  have ac : a = c := by
    funext x
    simpa [v] using (cover x 1).symm
  have bc : b = c := by
    funext y
    simpa [u] using (cover 1 y).symm
  exact ⟨ac, bc, by simpa [ac, bc] using cover⟩

-- Success at the sum test forces additivity, including zeros.
theorem addition (f : K → K)
    (inc : ∀ a b c, a+b+c = 0 → f a + f b + f c = 0) (zero : f 0 = 0) :
    ∀ a b, f (a+b) = f a + f b := by
  intro a b
  have h := inc a b (-(a+b)) (by ring)
  have g := inc (a+b) 0 (-(a+b)) (by ring)
  rw [zero, add_zero] at g
  exact add_right_cancel (g.trans h.symm)

-- Matching one mixed point forces two diagonal scalings to agree.
theorem same_scale (s t a b d : K) (ha : a ≠ 0) (hb : b ≠ 0)
    (x : s*a = d*a) (y : t*b = d*b) : s = t := by
  exact (mul_right_cancel₀ ha x).trans (mul_right_cancel₀ hb y).symm

#print axioms Golden.Incidence.ratio_test
#print axioms Golden.Incidence.triangle
#print axioms Golden.Incidence.addition
#print axioms Golden.Incidence.same_scale
end Golden.Incidence
