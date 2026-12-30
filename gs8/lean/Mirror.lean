import Geometry

namespace Golden.Maps

theorem rec_cast (q : ℕ) (v : Seed) (i : ℕ) :
    (term v (i+2) : ZMod q) + term v i = 18*(term v (i+1) : ZMod q) := by
  have h := congrArg (fun a : ℕ => (a : ZMod q)) (recurrence v i)
  push_cast at h
  exact h

theorem reflection (q m i : ℕ)
    (h₀ : (term (3,2) (i+m+2) : ZMod q) = 59)
    (h₁ : (term (3,2) (i+m+3) : ZMod q) = 1061) :
    (term (3,2) i : ZMod q) = -(term (4,1) m : ZMod q) ∧
    (term (3,2) (i+1) : ZMod q) - 18*term (3,2) i = (term (4,1) (m+1) : ZMod q) := by
  induction m generalizing i with
  | zero =>
    rw [show term (4,1) 0 = 41 by rfl, show term (4,1) (0+1) = 739 by rfl]
    push_cast
    have e := rec_cast q (3,2) (i+1)
    rw [Nat.add_zero] at h₀ h₁
    have h₂ : (term (3,2) (i+1) : ZMod q) = 1 := by
      linear_combination e - h₁ + 18*h₀
    have h₃ : (term (3,2) i : ZMod q) = -41 := by
      linear_combination rec_cast q (3,2) i - h₀ + 18*h₂
    exact ⟨h₃,by rw [h₂,h₃]; ring⟩
  | succ m ih =>
    rw [show i+(m+1) = i+1+m by omega] at h₀ h₁
    obtain ⟨a,b⟩ := ih (i+1) h₀ h₁
    have h : (term (3,2) i : ZMod q) = -(term (4,1) (m+1) : ZMod q) := by
      linear_combination rec_cast q (3,2) i - b
    refine ⟨h,?_⟩
    linear_combination a - 18*h - rec_cast q (4,1) m

theorem infinitely_in_41 {q : ℕ} (hq : 0 < q) (i : ℕ) (hd : q ∣ term (3,2) i) :
    {j | q ∣ term (4,1) j}.Infinite := by
  apply Set.infinite_of_forall_exists_gt
  intro N
  let k := N+i+3
  let j := period q * k - (i+2)
  have hp := Nat.mul_le_mul_right k (period_pos hq)
  have ej : i+j+2 = period q * k := by unfold j k at *; omega
  have ej' : i+j+3 = 1 + period q * k := by omega
  have hj : N < j := by unfold j k at *; omega
  have per (x : ℕ) :
      (term (3,2) (x + period q * k) : ZMod q) = (term (3,2) x : ZMod q) :=
    (ZMod.natCast_eq_natCast_iff ..).mpr ((recurrence (3,2)).periodic q x k)
  have e := (reflection q j i (by
    rw [ej, ← zero_add (period q*k), per,show term (3,2) 0 = 59 by rfl]; push_cast; rfl)
    (by rw [ej',per,show term (3,2) 1 = 1061 by rfl]; push_cast; rfl)).1
  rw [(CharP.cast_eq_zero_iff (ZMod q) q _).mpr hd] at e
  refine ⟨j,?_,hj⟩
  exact (CharP.cast_eq_zero_iff (ZMod q) q _).mp (by simpa using e.symm)

end Golden.Maps
