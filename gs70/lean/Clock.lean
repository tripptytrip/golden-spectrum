import Mathlib.Tactic.Ring
import Mathlib.Data.Finset.Card

/-! GS70. Local statements for the timing inequalities and the two controls. -/
namespace Golden.Clock

theorem erased (j u : ℤ) (h : 0 ≤ u ∧ u ≤ 2) :
    -1 ≤ 3*j+1-(3*j+u) ∧ 3*j+1-(3*j+u) ≤ 1 := by
  omega

theorem signed_bound (s x : ℤ) (hs : s = 1 ∨ s = -1)
    (hx : -1 ≤ x ∧ x ≤ 1) : -1 ≤ s*x ∧ s*x ≤ 1 := by
  rcases hs with rfl | rfl <;> simp only [neg_mul, one_mul] <;> omega

theorem pair_radius (a b : ℤ)
    (ha : -1 ≤ a ∧ a ≤ 1) (hb : -1 ≤ b ∧ b ≤ 1) :
    -2 ≤ a+b ∧ a+b ≤ 2 := by omega

theorem four_radius (a b : ℤ)
    (ha : -2 ≤ a ∧ a ≤ 2) (hb : -2 ≤ b ∧ b ≤ 2) :
    -4 ≤ a-b ∧ a-b ≤ 4 := by omega

theorem position_only (j u z : ℤ) (hu : -4 ≤ u ∧ u ≤ 4) (h : 3*j+u=3*z) :
    -1 ≤ j-z ∧ j-z ≤ 1 := by omega

theorem reversal (j k u v t : ℤ) (h : 3*j+u+(3*k+v)+3=3*t) :
    j+k+1+(u+v)/3=t := by omega

theorem multiply_gap (r a b z m : ℤ) (h : a=b+m*z) :
    r*a=r*b+m*(r*z) := by rw [h]; ring

theorem bend (A B C D : ℤ) :
    (A+B+C+D) - (A-B+C-D) - (A+B-C-D) + (A-B-C+D) = 4*D := by ring

theorem flat (A B C : ℤ) :
    (A+B+C) - (A-B+C) - (A+B-C) + (A-B-C) = 0 := by ring

theorem equal_size {V : Type} (trueEdges kept : Finset V)
    (h : trueEdges ⊆ kept) (n : trueEdges.card = kept.card) : trueEdges = kept :=
  Finset.eq_of_subset_of_card_le h n.ge

end Golden.Clock

#print axioms Golden.Clock.erased
#print axioms Golden.Clock.signed_bound
#print axioms Golden.Clock.pair_radius
#print axioms Golden.Clock.four_radius
#print axioms Golden.Clock.position_only
#print axioms Golden.Clock.reversal
#print axioms Golden.Clock.multiply_gap
#print axioms Golden.Clock.bend
#print axioms Golden.Clock.flat
#print axioms Golden.Clock.equal_size
