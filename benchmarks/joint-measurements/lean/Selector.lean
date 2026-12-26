import Width

namespace Joint

structure Unit where
  a : Int
  b : Int
  c : Int
  d : Int
  bias : Int

def first : Unit := ⟨1, 0, 0, -1, 0⟩
def second : Unit := ⟨1, 1, -1, -1, 0⟩

def fires (w : Unit) (core p rest outside : Nat) : Prop :=
  0 < w.a * core + w.b * p + w.c * rest + w.d * outside + w.bias

def accept (core p rest outside : Nat) : Prop :=
  fires first core p rest outside ∨ fires second core p rest outside

theorem fitted_rule (c p r o : Nat) :
    accept c p r o ↔ o < c ∨ o + r < c + p := by
  unfold accept fires first second
  dsimp
  omega

theorem largest (c p r q t o : Nat) (same : p+r = q+t) (big : p ≤ q)
    (ok : accept c p r o) : accept c q t o := by
  rw [fitted_rule] at *
  omega

/- The second test uses a complete group of core plus one partner. -/
theorem clique_cost (s u : Nat) (one : 0 < u) : cost (s+1) 0 ≤ cost s u := by
  have a := Nat.mul_le_mul_left s one
  rw [Nat.mul_one] at a
  unfold cost
  simp only [Nat.mul_zero, Nat.add_zero, Nat.add_sub_cancel, Nat.add_mul, Nat.one_mul]
  rw [Nat.mul_sub, Nat.mul_one]
  omega

/- Counts 2200 twice, 70 twenty times, 4 a thousand times. This prefix
   is used only on indices up to 1022. The lower bounds also hold beyond. -/
def mass (i : Nat) := 4*i + 66*min i 22 + 2130*min i 2

def wins (s u : Nat) : Prop := 9800 < mass s + mass (s+u)

theorem optimum31 :
    (mass 1022 = 9800 ∧ wins 2 15 ∧ cost 2 15 = 31) ∧
    ∀ s u : Nat, 1 ≤ s → wins s u → 31 ≤ cost s u := by
  constructor
  · unfold wins mass cost
    decide
  intro s u pos good
  unfold wins mass at good
  unfold cost
  by_cases h : s < 9
  · have cases_s : s=1 ∨ s=2 ∨ s=3 ∨ s=4 ∨ s=5 ∨ s=6 ∨ s=7 ∨ s=8 := by omega
    rcases cases_s with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> omega
  · have a := Nat.mul_le_mul (show 9 ≤ s by omega) (show 8 ≤ s-1 by omega)
    omega

theorem star472 : wins 1 472 ∧ cost 1 472 = 472 ∧ ∀ u, wins 1 u → 472 ≤ cost 1 u := by
  refine ⟨?_, ?_, ?_⟩
  · unfold wins mass
    decide
  · decide
  intro u h
  unfold wins mass at h
  unfold cost
  omega

theorem clique45 : wins 10 0 ∧ cost 10 0 = 45 ∧ ∀ s, wins s 0 → 45 ≤ cost s 0 := by
  refine ⟨?_, ?_, ?_⟩
  · unfold wins mass
    decide
  · decide
  intro s h
  unfold wins mass at h
  have a := Nat.mul_le_mul (show 10 ≤ s by omega) (show 9 ≤ s-1 by omega)
  unfold cost
  omega

end Joint

#print axioms Joint.fitted_rule
#print axioms Joint.largest
#print axioms Joint.clique_cost
#print axioms Joint.optimum31
#print axioms Joint.star472
#print axioms Joint.clique45
