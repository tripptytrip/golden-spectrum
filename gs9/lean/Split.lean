import Signature

namespace Golden.Powers
open Golden.Maps
variable {p : ℕ} [Fact p.Prime]

theorem label_zero (x : Seed) :
    (label x : ZMod p) = 0 ↔ (x.1 : ZMod p)^2 = 5*(x.2 : ZMod p)^2 := by
  rw [← sub_eq_zero (a := (x.1 : ZMod p)^2)]
  rcases le_total (5*x.2^2) (x.1^2) with h|h
  · simp only [label,Nat.sub_eq_zero_of_le h,add_zero,Nat.cast_sub h]
    push_cast
    rfl
  · simp only [label,Nat.sub_eq_zero_of_le h,zero_add,Nat.cast_sub h]
    push_cast
    rw [sub_eq_zero,sub_eq_zero,eq_comm]

theorem split_at_hit {v : Seed} (hv : start v) (hit : occurs p v) :
    (4 : ZMod p) ≠ 0 ∧ (label v : ZMod p) ≠ 0 ∧ ∃ s : ZMod p, s^2 = 5 := by
  obtain ⟨j,hj⟩ := hit
  have hp := Fact.out (p := p.Prime)
  have high : 11 ≤ p := le_of_not_gt (fun h => no_small hv j p hp h hj)
  have nz (q : ℕ) (hq : 0 < q) (hlt : q < 11) : (q : ZMod p) ≠ 0 :=
    (CharP.cast_eq_zero_iff _ p _).not.mpr (Nat.not_dvd_of_pos_of_lt hq (by omega))
  have h5 : (5 : ZMod p) ≠ 0 := by simpa using nz 5 (by decide) (by decide)
  refine ⟨by simpa using nz 4 (by decide) (by decide),?_⟩
  have he := (form p (point v j)).mp hj
  have hn := nonzero_mod (p := p) hv j
  constructor
  · intro h
    rw [← label_point v j,label_zero] at h
    exact form_nonzero h5 (not_and_or.mpr hn) h he
  · generalize (point v j).1 = t, (point v j).2 = r at he hn
    have hr : (r : ZMod p) ≠ 0 := by
      intro e
      exact hn.elim (fun h => h (by simpa [e] using he)) (fun h => h e)
    refine ⟨(2*t+5*r)/r,?_⟩
    rw [div_pow,div_eq_iff (pow_ne_zero _ hr)]
    linear_combination 4*he

theorem denom {v : Seed} {s : ZMod p} (hs : s^2 = 5)
    (hv : (label v : ZMod p) ≠ 0) : ev (-s) v ≠ 0 := by
  intro he
  apply hv
  rw [label_zero]
  unfold ev at he
  linear_combination (v.1 + s*v.2)*he + (v.2 : ZMod p)^2*hs

end Golden.Powers
