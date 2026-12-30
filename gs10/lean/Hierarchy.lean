import Parity

namespace Golden.Powers

/-- Normalization at even labels depends only on the exponent modulo three. -/
theorem even_raw {v : Seed} (hv : both v) {m : ℕ} (hm : label v = 4*m)
    (ho : ¬2 ∣ m) (k : ℕ) :
    ∃ c x, power v k = scale c x ∧ (both x ∨ ¬2 ∣ label x) ∧
      label x = if 3 ∣ k then m^k else 4*m^k := by
  obtain ⟨z,hz,ez⟩ := power3_normal hv hm
  let n := k/3
  have eq := power_three v z hz n
  have en : label (power z n) = m^(3*n) := by rw [label_power,ez,pow_mul]
  have odd : ¬2 ∣ label (power z n) := by
    rw [en]
    exact fun e => ho (Nat.prime_two.dvd_of_dvd_pow e)
  rcases (show k=3*n ∨ k=3*n+1 ∨ k=3*n+2 by unfold n; omega) with a|a|a
  · refine ⟨8^n,power z n,by rw [a,eq],Or.inr odd,?_⟩
    rw [ite_eq_left (by omega : 3 ∣ k),a,en]
  · refine ⟨8^n*1,prod (power z n) v,?_,Or.inl (pair_aux odd hv),?_⟩
    · have e : v = scale 1 v := by simp [scale]
      rw [a,power,eq]
      exact (congrArg (prod (scale (8^n) (power z n))) e).trans (scaled_prod ..)
    · rw [ite_eq_right (by omega : ¬3 ∣ k),a,label_prod,en,hm,pow_succ]
      ring
  · obtain ⟨y,hy,by',ey⟩ := power2_normal hv hm
    refine ⟨8^n*2,prod (power z n) y,?_,Or.inl (pair_aux odd by'),?_⟩
    · rw [a,power_add,hy,eq,scaled_prod]
    · rw [ite_eq_right (by omega : ¬3 ∣ k),a,label_prod,en,ey,pow_add]
      ring

theorem exact_content {v : Seed} (hv : start v) {k c : ℕ} {x : Seed}
    (he : power v k = scale c x) (hx : both x ∨ ¬2 ∣ label x) :
    content (power v k) = c := by
  have eq : content (power v k) = c * content x := by
    rw [he]
    exact Nat.gcd_mul_left _ _ _
  have e : content x = 1 := by
    by_contra hh
    obtain ⟨p,hp,hd⟩ := Nat.exists_prime_and_dvd hh
    have hp2 := content_two hv k p hp (hd.trans (by rw [eq]; exact dvd_mul_left _ _))
    subst p
    have ht := hd.trans (Nat.gcd_dvd_left _ _)
    have hr := hd.trans (Nat.gcd_dvd_right _ _)
    rcases hx with h|h
    · have := h.1
      omega
    · have a := mod_two_sq x.1
      have b := mod_two_sq x.2
      unfold label at h
      omega
  rw [eq,e,mul_one]

theorem even_label {v : Seed} (hv : start v) (he : 2 ∣ label v) (h : ℕ) :
    let m := label v / 4
    let k := 2*h+1
    ∃ w d, start w ∧ label w = (if 3 ∣ k then m^k else 4*m^k) ∧
      ∀ i, term v i ∣ term w (k*i+h+d) := by
  have h₀ := even_coords hv he
  obtain ⟨m,hm,ho⟩ := four_odd h₀
  let k := 2*h+1
  obtain ⟨c,x,hx,odd,l⟩ := even_raw h₀ hm ho k
  have hg := exact_content hv hx odd
  have hk : 0 < k := by unfold k; omega
  obtain ⟨w,d,hw,e⟩ := reduction hv hk
  have eq : label w = label x := by
    have eq₁ := power_label e
    have eq₂ := label_power v k
    rw [hx,label_scale,← hg] at eq₂
    have hp : 0 < content (power v k) :=
      Nat.gcd_pos_of_pos_left _ (pos_power hv (2*h)).1
    exact Nat.eq_of_mul_eq_mul_left (by positivity) (eq₁.trans eq₂.symm)
  refine ⟨w,d,hw,?_,transfer hv e⟩
  rw [hm,Nat.mul_div_cancel_left m (by decide : 0 < 4),eq]
  exact l

end Golden.Powers
