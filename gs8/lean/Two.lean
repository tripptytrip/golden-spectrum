import Unique

namespace Golden.Maps

theorem primitive_mul {p : ℕ} (hp : p.Prime) (hl : 11 < p) {v : Seed}
    (he : U v = 11*p) : v.1.Coprime v.2 ∧ ¬5 ∣ v.1 := by
  have h11 : Nat.Prime 11 := by decide
  have h5 : Nat.Prime 5 := by decide
  constructor
  · apply Nat.coprime_of_dvd
    intro q hq ht hr
    have hd : q*q ∣ 11*p := by
      rw [← he,U,sq,sq,mul_assoc 5 v.1]
      exact dvd_add (dvd_add (Nat.mul_dvd_mul ht ht)
        (dvd_mul_of_dvd_right (Nat.mul_dvd_mul ht hr) _))
        (dvd_mul_of_dvd_right (Nat.mul_dvd_mul hr hr) _)
    rcases hq.dvd_mul.mp ((dvd_mul_right q q).trans hd) with h|h
    · have eq := (h11.eq_one_or_self_of_dvd q h).resolve_left hq.ne_one
      subst q
      have ht' := Nat.dvd_of_mul_dvd_mul_left (by decide) hd
      rcases hp.eq_one_or_self_of_dvd 11 ht' with a|a <;> omega
    · have eq := (hp.eq_one_or_self_of_dvd q h).resolve_left hq.ne_one
      subst q
      rw [mul_comm 11] at hd
      have ht' := Nat.dvd_of_mul_dvd_mul_left hp.pos hd
      have := Nat.le_of_dvd (by decide : 0 < 11) ht'
      omega
  · intro ht
    have hd : 5 ∣ 11*p := by
      rw [← he,U,sq,mul_assoc 5 v.1]
      exact dvd_add (dvd_add (dvd_mul_of_dvd_left ht _) (dvd_mul_right _ _)) (dvd_mul_right _ _)
    have hh := (h5.dvd_mul.mp hd).resolve_left (by decide)
    rcases hp.eq_one_or_self_of_dvd 5 hh with a|a <;> omega

theorem first_unit {p : ℕ} [Fact p.Prime] {v : Seed}
    (hv : start v) (hd : p ∣ U v) : (v.1 : ZMod p) ≠ 0 ∧ (v.2 : ZMod p) ≠ 0 := by
  have hxy : (v.1 : ZMod p) ≠ 0 ∨ (v.2 : ZMod p) ≠ 0 := nonzero_mod hv 0
  have hu := (form p v).mp hd
  have hr : (v.2 : ZMod p) ≠ 0 := by
    intro he
    exact hxy.elim (fun ht => ht (by simpa [he] using hu)) (fun hh => hh he)
  refine ⟨fun he => ?_,hr⟩
  have he5 : (5 : ZMod p) * (v.2 : ZMod p)^2 = 0 := by simpa [he] using hu
  have hp5 := (mul_eq_zero.mp he5).resolve_right (pow_ne_zero _ hr)
  have h5 : p ∣ 5 := (CharP.cast_eq_zero_iff (ZMod p) p 5).mp (by simpa using hp5)
  have hp := ((show Nat.Prime 5 by decide).eq_one_or_self_of_dvd p h5).resolve_left
    (Fact.out : p.Prime).ne_one
  subst p
  exact five_not hv 0 hd

section
variable {p : ℕ} [Fact p.Prime] {w a b : Seed}

theorem via_same (h : (a.2 : ZMod p) ≠ 0) (hs : Same p a b) :
    (Same p w a → Same p w b) ∧ (Other p w a → Other p w b) := by
  rw [same_iff] at hs
  rw [same_iff,same_iff,other_iff,other_iff]
  constructor
  · intro he
    apply mul_left_cancel₀ h
    linear_combination (b.2 : ZMod p)*he + (w.2 : ZMod p)*hs
  · intro he
    apply mul_left_cancel₀ h
    linear_combination (b.2 : ZMod p)*he - (w.1 : ZMod p)*hs

theorem via_other (h : (a.1 : ZMod p) ≠ 0 ∧ (a.2 : ZMod p) ≠ 0) (hs : Other p a b) :
    (Same p w a → Other p w b) ∧ (Other p w a → Same p w b) := by
  rw [other_iff] at hs
  rw [same_iff,same_iff,other_iff,other_iff]
  constructor
  · intro he
    apply mul_left_cancel₀ h.2
    linear_combination (b.1 : ZMod p)*he + (w.2 : ZMod p)*hs
  · intro he
    apply mul_left_cancel₀ h.1
    linear_combination (b.2 : ZMod p)*he - (w.2 : ZMod p)*hs

end

theorem two_only {p : ℕ} (hp : p.Prime) (hl : 11 < p) {w a b : Seed}
    (ha : start a) (hb : start b) (hw : Pos w)
    (ea : U a = 11*p) (eb : U b = 11*p) (ew : U w = 11*p)
    (hs : Same p a b) (ho : Other 11 a b) : w = a ∨ w = b := by
  have h11 : Nat.Prime 11 := by decide
  let _ : Fact (Nat.Prime 11) := ⟨h11⟩
  let _ : Fact p.Prime := ⟨hp⟩
  have hc := (Nat.coprime_primes h11 hp).mpr hl.ne
  have hpa : p ∣ U a := ea.symm ▸ dvd_mul_left p 11
  have h11a : 11 ∣ U a := ea.symm ▸ dvd_mul_right 11 p
  have sp := via_same (w := w) (first_unit ha hpa).2 hs
  have s11 := via_other (w := w) (first_unit ha h11a) ho
  have fw := (primitive_mul hp hl ew).2
  rcases lines (show p ∣ U w by rw [ew]; exact dvd_mul_left _ _) hpa with x|x <;>
    rcases lines (show 11 ∣ U w by rw [ew]; exact dvd_mul_right _ _) h11a with y|y
  · exact Or.inl (same_unique hw (positive ha 0) ew ea
      ((Nat.modEq_and_modEq_iff_modEq_mul hc).mp ⟨y,x⟩))
  · exact Or.inr (same_unique hw (positive hb 0) ew eb
      ((Nat.modEq_and_modEq_iff_modEq_mul hc).mp ⟨s11.2 y,sp.1 x⟩))
  · exact (other_false hw (positive hb 0) ew eb fw hb.2.2.2.1
      ((Nat.modEq_and_modEq_iff_modEq_mul hc).mp ⟨s11.1 y,sp.2 x⟩)).elim
  · exact (other_false hw (positive ha 0) ew ea fw ha.2.2.2.1
      ((Nat.modEq_and_modEq_iff_modEq_mul hc).mp ⟨y,x⟩)).elim

end Golden.Maps
