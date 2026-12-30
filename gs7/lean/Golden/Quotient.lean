import Golden.Affine

/-! No progression of the family starting at 59 can eventually equal a
fixed dilation quotient from a strong divisibility sequence. -/
namespace Golden

structure StrongDiv (x : ℕ → ℕ) : Prop where
  pos : ∀ n, 0 < n → 0 < x n
  gcd : ∀ i j, 0 < i → 0 < j → Nat.gcd (x i) (x j) = x (Nat.gcd i j)

theorem StrongDiv.mono {x : ℕ → ℕ} (h : StrongDiv x) {i j : ℕ}
    (hi : 0 < i) (hj : 0 < j) (hd : i ∣ j) : x i ∣ x j := by
  have g := h.gcd i j hi hj
  rw [Nat.gcd_eq_left hd] at g
  exact g ▸ Nat.gcd_dvd_right (x i) (x j)

theorem StrongDiv.quotient {x : ℕ → ℕ} (h : StrongDiv x) {k m i A B : ℕ}
    (hk : 0 < k) (hm : 0 < m) (hi : 0 < i) (hc : Nat.Coprime k m)
    (ha : x (k*i) = x i * A) (hb : x (k*(m*i)) = x (m*i) * B) : A ∣ B := by
  obtain ⟨z,hz⟩ := h.mono hi (Nat.mul_pos hm hi) (dvd_mul_left _ _)
  have hd := h.gcd (k*i) (m*i) (Nat.mul_pos hk hi) (Nat.mul_pos hm hi)
  rw [Nat.gcd_mul_right,hc.gcd_eq_one,one_mul,ha,hz,Nat.gcd_mul_left] at hd
  have cp : A.Coprime z :=
    Nat.eq_of_mul_eq_mul_left (h.pos i hi) (hd.trans (mul_one _).symm)
  have hh := h.mono (Nat.mul_pos hk hi) (Nat.mul_pos hk (Nat.mul_pos hm hi))
    (Nat.mul_dvd_mul_left k (dvd_mul_left i m))
  rw [ha,hb,hz,mul_assoc] at hh
  exact cp.dvd_of_dvd_mul_left (Nat.dvd_of_mul_dvd_mul_left (h.pos i hi) hh)

theorem no_strong_quotient59 (a b c d k : ℕ) (ha : 0 < a) (hc : 0 < c)
    (hk : 0 < k) (x : ℕ → ℕ) (h : StrongDiv x) :
    ¬ ∃ N, ∀ n > N, x (k*(c*n+d)) = x (c*n+d) * term (3,2) (a*n+b) := by
  rintro ⟨L,hL⟩
  let m := k*c+1
  have hm : 1 < m := by have := Nat.mul_pos hk hc; unfold m; omega
  have hkm : Nat.Coprime k m := by
    unfold m
    rw [Nat.coprime_iff_gcd_eq_one, Nat.mul_comm k c]
    simp
  have he : (a,b) ≠ (a*m,a*k*d+b) := by
    have : a < a*m := by simpa using Nat.mul_lt_mul_of_pos_left hm ha
    exact fun e => this.ne (congrArg Prod.fst e)
  obtain ⟨N,hN⟩ := no_affine_division59 a b (a*m) (a*k*d+b) ha he
  let n := L+N+1
  have hn : L < n := by unfold n; omega
  have hn' : L < m*n+k*d := by have := Nat.mul_le_mul_right n hm.le; omega
  have e := hL (m*n+k*d) hn'
  rw [show c*(m*n+k*d)+d = m*(c*n+d) by unfold m; ring] at e
  have hi : 0 < c*n+d := Nat.add_pos_left (Nat.mul_pos hc (by omega)) d
  have hd := h.quotient hk (by omega) hi hkm (hL n hn) e
  rw [show a*(m*n+k*d)+b = a*m*n+(a*k*d+b) by ring] at hd
  exact hN n (by unfold n; omega) hd

end Golden
