import Two
import Mathlib.Tactic.Zify

namespace Golden.Maps

def A (v : Seed) : Seed := (5*v.2-v.1, 2*v.1+v.2)
def B (v : Seed) : Seed := (v.1+10*v.2, v.1-v.2)
def region (v : Seed) := v.2 < v.1 ∧ 2*v.1 ≤ 5*v.2

theorem sector (i : ℕ) : region (point (3,2) i) := by
  induction i with
  | zero => change 2 < 3 ∧ 2*3 ≤ 5*2; decide
  | succ i ih => simp only [point,step,region] at *; omega

theorem values {v : Seed} (h : region v) : U (A v) = 11 * U v ∧ U (B v) = 11 * U v := by
  obtain ⟨h₁,h₂⟩ := h
  have h₃ : v.1 ≤ 5*v.2 := by omega
  simp only [U,A,B]
  zify [h₁.le,h₃]
  constructor <;> ring

theorem relative_lines {v : Seed} (h : region v) :
    Same (U v) (A v) (B v) ∧ Other 11 (A v) (B v) := by
  obtain ⟨h₁,h₂⟩ := h
  have h₃ : v.1 ≤ 5*v.2 := by omega
  constructor
  · have he : (A v).2*(B v).1 = (A v).1*(B v).2 + 3*U v := by
      simp only [A,B,U]
      zify [h₁.le,h₃]
      ring
    unfold Same
    rw [he]
    exact ((Nat.modEq_iff_dvd' (by omega)).mpr (by
      rw [Nat.add_sub_cancel_left]; exact dvd_mul_left _ _))
  · have he : (A v).1*(B v).1 + 11*v.1^2 = 5*(A v).2*(B v).2 + 11*(5*v.2^2) := by
      simp only [A,B]
      zify [h₁.le,h₃]
      ring
    apply_fun (fun n : ℕ => n % 11) at he
    simpa [Nat.add_mod, Other, Nat.ModEq] using he

theorem label_gap {v : Seed} (h : region v) :
    label (A v) + 23 * (5*v.2^2) = label (B v) + 23 * v.1^2 := by
  obtain ⟨h₁,h₂⟩ := h
  have h₃ : v.1 ≤ 5*v.2 := by omega
  have ha : (A v).1^2 ≤ 5*(A v).2^2 := by
    have e : (A v).1 ≤ 2*(A v).2 := by unfold A; omega
    nlinarith [Nat.pow_le_pow_left e 2]
  have hb : 5*(B v).2^2 ≤ (B v).1^2 := by
    have e : 3*(B v).2 ≤ (B v).1 := by unfold B; omega
    nlinarith [Nat.pow_le_pow_left e 2]
  unfold label
  rw [Nat.sub_eq_zero_of_le ha,Nat.sub_eq_zero_of_le hb]
  zify [ha,hb]
  simp only [A,B,Nat.cast_sub h₃,Nat.cast_sub h₁.le]
  push_cast [h₁.le,h₃]
  ring

theorem gap253 (i : ℕ) :
    let v := point (3,2) i
    label (A v) + 253 = label (B v) ∨ label (B v) + 253 = label (A v) := by
  have he : label (point (3,2) i) = 11 := (label_point _ i).trans rfl
  unfold label at he
  have hg := label_gap (sector i)
  dsimp only
  omega

theorem constructed {v : Seed} (h : region v) (hp : (U v).Prime) (hl : 11 < U v) :
    start (A v) ∧ start (B v) ∧ A v ≠ B v := by
  obtain ⟨a,b⟩ := values h
  obtain ⟨a₁,a₂⟩ := primitive_mul hp hl a
  obtain ⟨b₁,b₂⟩ := primitive_mul hp hl b
  obtain ⟨h₁,h₂⟩ := h
  refine ⟨⟨?_,?_,a₁,a₂,Or.inl ?_⟩,⟨?_,?_,b₁,b₂,Or.inr ?_⟩,?_⟩ <;>
    simp only [A,B,ne_eq,Prod.mk.injEq] <;> omega

theorem nearest_iff (i : ℕ) (hp : (term (3,2) i).Prime) {w : Seed} (hw : start w) (j : ℕ) :
    let v := point (3,2) i
    term w j = 11*term (3,2) i ↔ j = 0 ∧ (w = A v ∨ w = B v) := by
  have hl : 11 < U (point (3,2) i) := lt_of_lt_of_le (by decide : 11 < 59)
    ((increasing (3,2) (by decide)).monotone (Nat.zero_le i))
  have h := sector i
  obtain ⟨ha,hb,_⟩ := constructed h hp hl
  obtain ⟨ea,eb⟩ := values h
  obtain ⟨hs,ho⟩ := relative_lines h
  constructor
  · intro he
    rcases two_only hp hl ha hb (positive hw j) ea eb he hs ho with x|x
    · obtain ⟨e,f⟩ := descent hw ha j 0 x
      exact ⟨f,Or.inl e⟩
    · obtain ⟨e,f⟩ := descent hw hb j 0 x
      exact ⟨f,Or.inr e⟩
  · rintro ⟨rfl,rfl|rfl⟩
    · exact ea
    · exact eb

end Golden.Maps
