import Geometry

namespace Golden.Maps

theorem mod_points {p : ℕ} (v w : Seed)
    (ha : v.1 ≡ w.1 [MOD p]) (hb : v.2 ≡ w.2 [MOD p]) (i : ℕ) :
    (point v i).1 ≡ (point w i).1 [MOD p] ∧ (point v i).2 ≡ (point w i).2 [MOD p] := by
  induction i with
  | zero => exact ⟨ha,hb⟩
  | succ i h => exact ⟨(h.1.mul_left 2).add (h.2.mul_left 5),h.1.add (h.2.mul_left 2)⟩

theorem mod_terms {p : ℕ} (v w : Seed)
    (ha : v.1 ≡ w.1 [MOD p]) (hb : v.2 ≡ w.2 [MOD p]) (i : ℕ) :
    term v i ≡ term w i [MOD p] := by
  obtain ⟨a,b⟩ := mod_points v w ha hb i
  exact ((a.pow 2).add ((a.mul_left 5).mul b)).add ((b.pow 2).mul_left 5)

def lift (P k : ℕ) : Seed := (3+10*(k*P), 2)

theorem lift_start {P k : ℕ} (hP : 0 < P) (hk : 0 < k) : start (lift P k) := by
  have hh := Nat.mul_pos hk hP
  have cp : Nat.Coprime (3+10*(k*P)) 2 := by
    rw [Nat.coprime_comm, Nat.prime_two.coprime_iff_not_dvd]
    omega
  simp only [start,lift]
  exact ⟨by omega,by decide,cp,by omega,Or.inr (by omega)⟩

theorem lift_label {P k : ℕ} (hP : 0 < P) (hk : 0 < k) : k < label (lift P k) := by
  have hh := Nat.mul_le_mul_left k hP
  have lt : k + 20 < (3+10*(k*P))^2 := by nlinarith
  simp only [label,lift]
  omega

theorem shared_labels {P : ℕ} (hP : 0 < P) :
    {M | ∃ v, start v ∧ label v = M ∧ v ≠ (3,2) ∧
      ∀ p, p ∣ P → ∀ i, p ∣ term (3,2) i → p ∣ term v i}.Infinite := by
  apply Set.infinite_of_forall_exists_gt
  intro N
  let k := N+1
  have hk : 0 < k := by unfold k; omega
  have hh := Nat.mul_pos hk hP
  refine ⟨label (lift P k), ⟨lift P k, lift_start hP hk, rfl, ?_, ?_⟩,
    lt_trans (show N < k by unfold k; omega) (lift_label hP hk)⟩
  · simp only [lift,ne_eq,Prod.mk.injEq]; omega
  · intro p hp i h
    have ha : 3+10*(k*P) ≡ 3 [MOD P] := by rw [← mul_assoc]; simp [Nat.ModEq,Nat.add_mod]
    have he := mod_terms (lift P k) (3,2) ha (Nat.ModEq.refl 2) i
    exact (he.dvd_iff hp).mpr h

end Golden.Maps
