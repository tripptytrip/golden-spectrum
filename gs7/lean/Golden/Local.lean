import Golden.Arithmetic
import Mathlib.Tactic.LinearCombination
import Mathlib.FieldTheory.Finite.Basic

/-! The local admissibility argument in GS6 works simultaneously at all indices. -/
namespace Golden

section
variable {K : Type} [Field K]

theorem form_nonzero {x y : K} (h5 : (5 : K) ≠ 0)
    (hne : ¬ (x = 0 ∧ y = 0)) (hD : x^2 = 5*y^2) :
    x^2 + 5*x*y + 5*y^2 ≠ 0 := by
  intro hz
  have hy : y ≠ 0 := by
    intro h
    rw [h] at hD
    simp at hD
    exact hne ⟨hD,h⟩
  have h : 5*y*(x + 2*y) = 0 := by linear_combination hz - hD
  have he := (mul_eq_zero.mp h).resolve_left (mul_ne_zero h5 hy)
  apply hy
  have : y^2 = 0 := by linear_combination (x - 2*y)*he - hD
  simpa using this

end

theorem mod_step_nonzero {p : ℕ} [Fact p.Prime] {v : Seed}
    (h : ¬ ((v.1 : ZMod p) = 0 ∧ (v.2 : ZMod p) = 0)) (n : ℕ) :
    ¬ (((point v n).1 : ZMod p) = 0 ∧ ((point v n).2 : ZMod p) = 0) := by
  induction n with
  | zero => exact h
  | succ n ih =>
    rintro ⟨ha,hb⟩
    simp only [point,step] at ha hb
    push_cast at ha hb
    exact ih ⟨by linear_combination 5*hb - 2*ha, by linear_combination ha - 2*hb⟩

theorem admissible (p : ℕ) (hp : p.Prime) :
    ∃ v : Seed, ∀ n, ¬ p ∣ term v n := by
  let _ : Fact p.Prime := ⟨hp⟩
  by_cases h5 : (5 : ZMod p) = 0
  · have hd : p ∣ 5 := (CharP.cast_eq_zero_iff (ZMod p) p 5).mp (by simpa using h5)
    have he := ((show Nat.Prime 5 by decide).eq_one_or_self_of_dvd p hd).resolve_left hp.ne_one
    subst p
    refine ⟨(1,0), fun n hn => ?_⟩
    have h (i : ℕ) : ((point (1,0) i).1 : ZMod 5) ≠ 0 := by
      induction i with
      | zero => exact one_ne_zero (α := ZMod 5)
      | succ i ih =>
        simp only [point,step]
        push_cast
        rw [h5, zero_mul, add_zero]
        exact mul_ne_zero (by simpa using (CharP.cast_eq_zero_iff (ZMod 5) 5 2).not.mpr (by decide)) ih
    have hz := (CharP.cast_eq_zero_iff (ZMod 5) 5 _).mpr hn
    simp only [term,U] at hz
    push_cast at hz
    rw [h5] at hz
    exact h n (by simpa using hz)
  by_cases h : ∃ i, p ∣ term (1,0) i
  · obtain ⟨i,hi⟩ := h
    let v := point (1,0) i
    have hz : ((U v : ℕ) : ZMod p) = 0 := (CharP.cast_eq_zero_iff _ p _).mpr hi
    unfold U at hz
    push_cast at hz
    have hv : ¬ ((v.1 : ZMod p) = 0 ∧ (v.2 : ZMod p) = 0) :=
      mod_step_nonzero (p := p) (v := (1,0)) (by simp) i
    have hy : (v.2 : ZMod p) ≠ 0 := by
      intro hy
      exact hv ⟨by simpa [hy] using hz,hy⟩
    let w : Seed := (2*v.1 + 5*v.2, v.2)
    have hd (n : ℕ) : ((point w n).1 : ZMod p)^2 = 5*((point w n).2 : ZMod p)^2 := by
      induction n with
      | zero =>
        simp only [point,w]
        push_cast
        linear_combination 4*hz
      | succ n ih =>
        simp only [point,step]
        push_cast
        linear_combination -ih
    refine ⟨w,fun n hbad => ?_⟩
    have hw := mod_step_nonzero (p := p) (v := w) (fun ha => hy ha.2) n
    apply form_nonzero h5 hw (hd n)
    have hu := (CharP.cast_eq_zero_iff (ZMod p) p _).mpr hbad
    simp only [term,U] at hu
    push_cast at hu
    exact hu
  · exact ⟨(1,0),fun i hi => h ⟨i,hi⟩⟩

end Golden
