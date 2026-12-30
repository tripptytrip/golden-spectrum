import Transfer

namespace Golden.Powers

theorem mod_two_sq (n : ℕ) : n^2%2 = n%2 := by
  rw [sq,Nat.mul_mod]
  rcases (show n%2=0 ∨ n%2=1 by omega) with a|a <;> rw [a]

theorem mod_eight_sq {n : ℕ} (h : n%2 = 1) : n^2 % 8 = 1 := by
  obtain ⟨a,rfl⟩ := Nat.odd_iff.mpr h
  obtain ⟨b,hb⟩ := Nat.even_mul_succ_self a
  have he : (2*a+1)^2 = 8*b+1 := by nlinarith
  rw [he]
  omega

def both (v : Seed) := v.1%2 = 1 ∧ v.2%2 = 1

theorem even_coords {v : Seed} (hv : start v) (h : 2 ∣ label v) : both v := by
  have hd : ¬ (2 ∣ v.1 ∧ 2 ∣ v.2) := by
    intro e
    have f := Nat.dvd_gcd e.1 e.2
    rw [hv.2.2.1.gcd_eq_one] at f
    exact Nat.prime_two.not_dvd_one f
  have x := mod_two_sq v.1
  have y := mod_two_sq v.2
  unfold label at h
  unfold both
  omega

theorem four_odd {v : Seed} (h : both v) : ∃ m, label v = 4*m ∧ ¬2 ∣ m := by
  have a := mod_eight_sq h.1
  have b := mod_eight_sq h.2
  use label v / 4
  unfold label
  omega

theorem pair_aux {x : Seed} (ho : ¬2 ∣ label x) {y : Seed} (hy : both y) :
    both (prod x y) := by
  have pa := mod_two_sq x.1
  have pb := mod_two_sq x.2
  have e : x.1%2+x.2%2=1 := by unfold label at ho; omega
  have h1 := hy.1
  have h2 := hy.2
  simp only [both,prod,Nat.add_mod,Nat.mul_mod,h1,h2,Nat.mod_mod,
    show 5%2 = 1 by decide,one_mul,mul_one,e]
  exact ⟨trivial,trivial⟩

theorem power2_normal {v : Seed} (h : both v) {m : ℕ} (hm : label v = 4*m) :
    ∃ y, power v 2 = scale 2 y ∧ both y ∧ label y = 4*m^2 := by
  let y := ((v.1^2+5*v.2^2)/2, v.1*v.2)
  have a := mod_eight_sq h.1
  have b := mod_eight_sq h.2
  have e : power v 2 = scale 2 y := by
    ext <;> simp only [power,prod,scale,y] <;> nlinarith [show
      v.1^2+5*v.2^2 = 2*((v.1^2+5*v.2^2)/2) by omega]
  refine ⟨y,e,⟨by unfold y; omega, Nat.odd_iff.mp
    ((Nat.odd_iff.mpr h.1).mul (Nat.odd_iff.mpr h.2))⟩,?_⟩
  have l := label_power v 2
  rw [e,label_scale,hm] at l
  nlinarith

theorem power3_normal {v : Seed} (h : both v) {m : ℕ} (hm : label v = 4*m) :
    ∃ z, power v 3 = scale 8 z ∧ label z = m^3 := by
  let z := (v.1*((v.1^2+15*v.2^2)/8),v.2*((3*v.1^2+5*v.2^2)/8))
  have a := mod_eight_sq h.1
  have b := mod_eight_sq h.2
  have e : power v 3 = scale 8 z := by
    have h₁ : v.1^2+15*v.2^2 = 8*((v.1^2+15*v.2^2)/8) := by omega
    have h₂ : 3*v.1^2+5*v.2^2 = 8*((3*v.1^2+5*v.2^2)/8) := by omega
    ext <;> simp only [power,prod,scale,z] <;>
      nlinarith only [congrArg (fun n : ℕ => v.1*n) h₁,congrArg (fun n : ℕ => v.2*n) h₂]
  refine ⟨z,e,?_⟩
  have l := label_power v 3
  rw [e,label_scale,hm] at l
  nlinarith

theorem scaled_prod (c b : ℕ) (x y : Seed) :
    prod (scale c x) (scale b y) = scale (c*b) (prod x y) := by
  ext <;> simp only [prod,scale] <;> ring

theorem power_three (v z : Seed) (e : power v 3 = scale 8 z) (n : ℕ) :
    power v (3*n) = scale (8^n) (power z n) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [Nat.mul_succ,power_add,ih,e,scaled_prod,pow_succ,power]

end Golden.Powers
