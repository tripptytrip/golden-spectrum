import Agreement

namespace Golden.Powers
open Golden.Maps

/-- The designated term n of the k-th descendant at source index i. -/
def Lift (v : Seed) (i k n : ℕ) : Prop :=
  Odd k ∧ ∃ w a, Reduced v k w a ∧ n = term w (k*i+k/2+a)

theorem has_lift {v : Seed} (hv : start v) (i : ℕ) {k : ℕ} (ho : Odd k) :
    ∃! n, Lift v i k n := by
  have hk : 0 < k := by have := Nat.odd_iff.mp ho; omega
  obtain ⟨w,a,hw,e⟩ := reduction hv hk
  refine ⟨_,⟨ho,w,a,⟨hw,e⟩,rfl⟩,?_⟩
  rintro n ⟨_,z,b,hz,rfl⟩
  obtain ⟨rfl,rfl⟩ := unique hv hk hz (show Reduced v k w a from ⟨hw,e⟩)
  rfl

def basePair (v : Seed) (i : ℕ) := point (power (point v i) 2) 1

theorem base_label (v : Seed) (i : ℕ) : label (basePair v i) = label v ^ 2 := by
  rw [basePair,label_point,label_power,label_point]

theorem lift_real {v : Seed} {i k n : ℕ} (hn : Lift v i k n) :
    (power (basePair v i) k).1 = 2 * ((content (power v k))^2 * n) := by
  obtain ⟨ho,w,d,hw,rfl⟩ := hn
  have he : power (power (point v i) 2) k = power (power (point v i) k) 2 := by
    rw [← power_mult,← power_mult,mul_comm 2]
  have h : k = k/2*2+1 := by have := Nat.odd_iff.mp ho; omega
  have e : power (basePair v i) k =
      point (power (point (power (point v i) k) (k/2)) 2) 1 := by
    rw [basePair,power_point,he,mul_one,power_point _ (k/2) 2,point_add _ _ 1,mul_comm 2]
    exact congrArg _ h
  rw [e,shifted,power_point,point_add,hw.2,scale_point,point_add,U_scale,add_comm d,term,content_scaled _ hw.1]

theorem lift_coprime {v : Seed} (hv : start v) {i k n : ℕ} (hn : Lift v i k n) :
    n.Coprime 2 ∧ n.Coprime (label v) := by
  obtain ⟨ho,w,d,hw,rfl⟩ := hn
  constructor
  · exact (Nat.prime_two.coprime_iff_not_dvd.mpr (no_small hw.1 _ 2 Nat.prime_two
      (by decide))).symm
  · apply Nat.coprime_of_dvd
    intro p hp hd h
    let _ : Fact p.Prime := ⟨hp⟩
    have hk : k ≠ 0 := by have := Nat.odd_iff.mp ho; omega
    have he := dvd_pow h hk
    rw [← power_label hw.2] at he
    have hh : ¬ p ∣ content (power v k) := by
      intro hc
      have := content_two hv k p hp hc
      exact no_small hw.1 _ p hp (by omega) hd
    have hl := (hp.dvd_mul.mp he).resolve_left (fun e => hh (hp.dvd_of_dvd_pow e))
    exact (split_at_hit hw.1 ⟨_,hd⟩).2.1 ((CharP.cast_eq_zero_iff _ p _).mpr hl)

end Golden.Powers
