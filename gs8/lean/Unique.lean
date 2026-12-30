import Geometry

namespace Golden.Maps

theorem sizes {v : Seed} {N : ℕ} (h : Pos v) (e : U v = N) :
    v.1^2 < N ∧ 5*v.2^2 < N := by
  obtain ⟨ht,hr⟩ := h
  rw [← e,U]
  constructor <;> nlinarith [show 0 < v.1^2 by positivity, show 0 < v.2^2 by positivity]

theorem same_unique {v w : Seed} {N : ℕ} (hv : Pos v) (hw : Pos w)
    (ev : U v = N) (ew : U w = N) (he : Same N v w) : v = w := by
  obtain ⟨a,b⟩ := sizes hv ev
  obtain ⟨c,d⟩ := sizes hw ew
  have hdet : v.1*w.2 = v.2*w.1 := Nat.ModEq.eq_of_lt_of_lt he
    (by nlinarith [two_mul_le_add_sq v.1 w.2]) (by nlinarith [two_mul_le_add_sq v.2 w.1])
  have hn : 0 < N := by omega
  have hsq : v.1*v.1*N = w.1*w.1*N := by
    rw [← ew, show w.1*w.1 * U w = w.1*w.1 * U v by rw [ew,ev]]
    unfold U
    nlinarith only [congrArg (fun t : ℕ => t*t) hdet,
      congrArg (fun t : ℕ => v.1*w.1*t) hdet]
  have h₁ := Nat.mul_self_inj.mp (Nat.eq_of_mul_eq_mul_right hn hsq)
  rw [← h₁,mul_comm v.2] at hdet
  exact Prod.ext h₁ (Nat.eq_of_mul_eq_mul_left hv.1 hdet).symm

theorem other_false {v w : Seed} {N : ℕ} (hv : Pos v) (hw : Pos w)
    (ev : U v = N) (ew : U w = N) (fv : ¬ 5 ∣ v.1) (fw : ¬ 5 ∣ w.1)
    (he : Other N v w) : False := by
  obtain ⟨a,b⟩ := sizes hv ev
  obtain ⟨c,d⟩ := sizes hw ew
  have hh : v.1*w.1 = 5*v.2*w.2 := Nat.ModEq.eq_of_lt_of_lt he
    (by nlinarith [two_mul_le_add_sq v.1 w.1]) (by nlinarith [two_mul_le_add_sq v.2 w.2])
  have hd : 5 ∣ v.1*w.1 := by rw [hh,mul_assoc]; exact dvd_mul_right _ _
  exact fw (((show Nat.Prime 5 by decide).dvd_mul.mp hd).resolve_left fv)

theorem prime_unique {v w : Seed} (hv : start v) (hw : start w) {i j p : ℕ}
    (hp : p.Prime) (ev : term v i = p) (ew : term w j = p) : v = w ∧ i = j := by
  let _ : Fact p.Prime := ⟨hp⟩
  have dv : p ∣ U (point v i) := dvd_of_eq ev.symm
  have dw : p ∣ U (point w j) := dvd_of_eq ew.symm
  cases lines dv dw with
  | inl h => exact descent hv hw i j (same_unique (positive hv i) (positive hw j) ev ew h)
  | inr h => exact (other_false (positive hv i) (positive hw j) ev ew
      (five_free hv i) (five_free hw j) h).elim

theorem five_not {v : Seed} (h : start v) (i : ℕ) : ¬ 5 ∣ term v i := by
  let _ : Fact (Nat.Prime 5) := ⟨by decide⟩
  intro hd
  have hu := (form 5 (point v i)).mp hd
  have he : ((point v i).1 : ZMod 5) = 0 := by
    simpa [show (5 : ZMod 5) = 0 by decide] using hu
  exact five_free h i ((CharP.cast_eq_zero_iff _ 5 _).mp he)

theorem no_small {v : Seed} (h : start v) (i : ℕ) (p : ℕ)
    (hp : p.Prime) (hl : p < 11) : ¬ p ∣ term v i := by
  by_cases he : p = 5
  · subst p; exact five_not h i
  have aniso : ∀ a b : ZMod p, a^2 + 5*a*b + 5*b^2 = 0 → a = 0 ∧ b = 0 := by
    interval_cases p <;> first | contradiction | revert hp; decide
  intro hd
  obtain ⟨a,b⟩ := aniso _ _ ((form p (point v i)).mp hd)
  let _ : Fact p.Prime := ⟨hp⟩
  exact (nonzero_mod (p := p) h i).elim (fun hn => hn a) (fun hn => hn b)

theorem proper_lower_bound {v : Seed} (h : start v) (i p : ℕ)
    (hd : p ∣ term v i) (hlt : p < term v i) : 11*p ≤ term v i := by
  obtain ⟨k,hk⟩ := hd
  have hk1 : k ≠ 1 := by intro eq; rw [eq,mul_one] at hk; omega
  obtain ⟨q,hq,hqd⟩ := Nat.exists_prime_and_dvd hk1
  have hq11 : 11 ≤ q := by
    by_contra! hle
    apply no_small h i q hq hle
    rw [hk]
    exact dvd_mul_of_dvd_right hqd _
  have hkpos : 0 < k := Nat.pos_of_ne_zero (by intro hz; rw [hz,mul_zero] at hk; omega)
  rw [hk,mul_comm 11]
  exact Nat.mul_le_mul_left _ (hq11.trans (Nat.le_of_dvd hkpos hqd))

end Golden.Maps
