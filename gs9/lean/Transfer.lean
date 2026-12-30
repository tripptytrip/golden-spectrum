import Primitive

namespace Golden.Powers

theorem power_label {v w : Seed} {k d : ℕ}
    (e : power v k = scale (content (power v k)) (point w d)) :
    (content (power v k))^2 * label w = label v ^ k := by
  have h := label_power v k
  rw [e,label_scale,label_point] at h
  exact h

/-- Every term, with its full multiplicity, divides a term in the descendant. -/
theorem transfer {v w : Seed} (hv : start v) {h d : ℕ}
    (e : power v (2*h+1) = scale (content (power v (2*h+1))) (point w d)) (i : ℕ) :
    term v i ∣ term w ((2*h+1)*i+h+d) := by
  have ht := raw_odd (point v i) h
  rw [power_point,point_add,e,scale_point,point_add,U_scale] at ht
  rw [add_comm d] at ht
  exact ((coprime_content hv i (2*h+1)).pow_right 2).dvd_of_dvd_mul_left ht

theorem all_families {v : Seed} (hv : start v) (h : ℕ) :
    ∃ w d, start w ∧
      (content (power v (2*h+1)))^2 * label w = label v ^ (2*h+1) ∧
      ∀ i, term v i ∣ term w ((2*h+1)*i+h+d) := by
  obtain ⟨w,d,hw,e⟩ := reduction hv (by omega : 0 < 2*h+1)
  exact ⟨w,d,hw,power_label e,transfer hv e⟩

theorem odd_base_power {v : Seed} (hv : start v) (ho : ¬ 2 ∣ label v) (k : ℕ) :
    content (power v k) = 1 := by
  by_contra he
  obtain ⟨p,hp,hd⟩ := Nat.exists_prime_and_dvd he
  have eq := content_two hv k p hp hd
  subst p
  have x := hd.trans (Nat.gcd_dvd_left _ _)
  have y := hd.trans (Nat.gcd_dvd_right _ _)
  apply ho
  apply Nat.prime_two.dvd_of_dvd_pow (m := label v) (n := k)
  rw [← label_power,label]
  have a := dvd_mul_of_dvd_left x (power v k).1
  have b := dvd_mul_of_dvd_left y (power v k).2
  rw [sq,sq]
  omega

theorem odd_label {v : Seed} (hv : start v) (ho : ¬2 ∣ label v) (h : ℕ) :
    ∃ w d, start w ∧ label w = label v ^ (2*h+1) ∧
      ∀ i, term v i ∣ term w ((2*h+1)*i+h+d) := by
  obtain ⟨w,d,hw,e,t⟩ := all_families hv h
  rw [odd_base_power hv ho,one_pow,one_mul] at e
  exact ⟨w,d,hw,e,t⟩

end Golden.Powers
