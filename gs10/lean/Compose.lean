import Hierarchy

/-! A reduced power determines a unique pair and offset. -/
namespace Golden.Powers
open Golden.Maps

theorem power_mult (v : Seed) (k l : ℕ) :
    power v (k*l) = power (power v k) l := by
  induction l with
  | zero => rw [mul_zero]; rfl
  | succ l ih => rw [Nat.mul_succ,power_add,ih,power]

theorem power_scaled (v : Seed) (c l : ℕ) :
    power (scale c v) l = scale (c^l) (power v l) := by
  induction l with
  | zero => simp [power,scale]
  | succ l ih => rw [power,ih,scaled_prod,pow_succ,power]

theorem content_point {v : Seed} (h : start v) (n : ℕ) :
    content (point v n) = 1 := by
  by_contra bad
  obtain ⟨p,hp,hd⟩ := Nat.exists_prime_and_dvd bad
  let _ : Fact p.Prime := ⟨hp⟩
  have hn := nonzero_mod (p := p) h n
  rw [CharP.cast_eq_zero_iff,CharP.cast_eq_zero_iff] at hn
  exact hn.elim (fun he => he (hd.trans (Nat.gcd_dvd_left _ _)))
    (fun he => he (hd.trans (Nat.gcd_dvd_right _ _)))

theorem content_scaled (c : ℕ) {v : Seed} (h : start v) (n : ℕ) :
    content (scale c (point v n)) = c := by
  have e : content (scale c (point v n)) = c*content (point v n) := Nat.gcd_mul_left _ _ _
  rw [e,content_point h,mul_one]

def Reduced (v : Seed) (k : ℕ) (w : Seed) (d : ℕ) :=
  start w ∧ power v k = scale (content (power v k)) (point w d)

theorem unique {v w z : Seed} (hv : start v) {k d a : ℕ} (hk : 0 < k)
    (hw : Reduced v k w d) (hz : Reduced v k z a) : w = z ∧ d = a := by
  have h : 0 < content (power v k) := by
    obtain ⟨i,rfl⟩ := Nat.exists_eq_succ_of_ne_zero (Nat.ne_of_gt hk)
    exact Nat.gcd_pos_of_pos_left _ (pos_power hv i).1
  have e := hw.2.symm.trans hz.2
  simp only [scale,Prod.mk.injEq] at e
  exact descent hw.1 hz.1 d a (Prod.ext (Nat.eq_of_mul_eq_mul_left h e.1)
    (Nat.eq_of_mul_eq_mul_left h e.2))

theorem compose {v w z : Seed} {k d l a : ℕ}
    (hw : Reduced v k w d) (hz : Reduced w l z a) : Reduced v (k*l) z (l*d+a) := by
  refine ⟨hz.1,?_⟩
  have e : power v (k*l) =
      scale ((content (power v k))^l * content (power w l)) (point z (l*d+a)) := by
    rw [power_mult,hw.2,power_scaled,power_point,hz.2,scale_point,point_add,add_comm a]
    rw [content_scaled _ hw.1,content_scaled _ hz.1]
    ext <;> simp [scale,mul_assoc]
  rw [e,content_scaled _ hz.1]

theorem compose_indices (h b d a i : ℕ) :
    (2*b+1)*((2*h+1)*i+h+d)+b+a =
    ((2*h+1)*(2*b+1))*i + (2*h*b+h+b) + ((2*b+1)*d+a) := by ring

end Golden.Powers
