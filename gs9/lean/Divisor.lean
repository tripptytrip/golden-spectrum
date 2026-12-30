import Lift
import Mathlib.Algebra.QuadraticAlgebra.Basic

/-! Work modulo an arbitrary common divisor. It may be composite. -/
namespace Golden.Powers

abbrev Quad (q : ℕ) := QuadraticAlgebra (ZMod q) 5 0
def elem (q : ℕ) (v : Seed) : Quad q := ⟨v.1,v.2⟩

theorem elem_power (q : ℕ) (v : Seed) (k : ℕ) :
    elem q (power v k) = (elem q v)^k := by
  induction k with
  | zero => simp [power,elem]
  | succ k ih =>
    rw [pow_succ,← ih,power]
    ext <;> simp [prod,elem]

theorem elem_unit {q : ℕ} {v : Seed} (h : q.Coprime (label v)) :
    IsUnit (elem q v) := by
  have hu := (ZMod.isUnit_iff_coprime (label v) q).mpr h.symm
  rw [QuadraticAlgebra.isUnit_iff_norm_isUnit,QuadraticAlgebra.norm_def]
  rcases le_total (5*v.2^2) (v.1^2) with a|a
  · have e : (label v : ZMod q) = (v.1 : ZMod q)*(v.1 : ZMod q)-5*v.2*v.2 := by
      simp only [label,Nat.sub_eq_zero_of_le a,add_zero,Nat.cast_sub a]
      push_cast
      ring
    simpa [elem,e] using hu
  · have e : -(label v : ZMod q) = (v.1 : ZMod q)*(v.1 : ZMod q)-5*v.2*v.2 := by
      simp only [label,Nat.sub_eq_zero_of_le a,zero_add,Nat.cast_sub a]
      push_cast
      ring
    simpa [elem,e] using hu.neg

theorem pure_iff {q : ℕ} (h : q.Coprime 2) (x : Seed) :
    elem q x = -star (elem q x) ↔ q ∣ x.1 := by
  rw [QuadraticAlgebra.ext_iff]
  simp only [elem,QuadraticAlgebra.re_neg,QuadraticAlgebra.im_neg,
    QuadraticAlgebra.re_star,QuadraticAlgebra.im_star,zero_mul,add_zero,neg_neg,and_true]
  rw [eq_neg_iff_add_eq_zero,← two_mul,← CharP.cast_eq_zero_iff (ZMod q) q x.1]
  have hu : IsUnit (2 : ZMod q) := by
    simpa using (ZMod.isUnit_iff_coprime 2 q).mpr h.symm
  exact ⟨fun e => hu.mul_left_cancel (e.trans (mul_zero _).symm),
    fun e => by rw [e,mul_zero]⟩

theorem order_test {v : Seed} (hv : start v) (i : ℕ) {q : ℕ}
    (h2 : q.Coprime 2) (hm : q.Coprime (label v)) :
    ∃ o : ℕ, ∀ k n, Lift v i k n → (q ∣ n ↔ o ∣ k) := by
  let X := elem q (basePair v i)
  have hu : IsUnit X := elem_unit (by rw [base_label]; exact hm.pow_right 2)
  let Y := -star X
  let Z : Quad q := Y * (↑(hu.unit⁻¹) : Quad q)
  have hx : Z * X = Y := by unfold Z; rw [mul_assoc,hu.val_inv_mul,mul_one]
  refine ⟨orderOf Z,?_⟩
  intro k n hn
  have hc : q.Coprime (content (power v k)) := by
    apply Nat.coprime_of_dvd
    intro p hp hd hp'
    have he := content_two hv k p hp hp'
    subst p
    exact Nat.prime_two.not_dvd_one (h2.gcd_eq_one ▸
      Nat.dvd_gcd hd (dvd_refl 2) : 2 ∣ 1)
  have hr : q ∣ (power (basePair v i) k).1 ↔ q ∣ n := by
    rw [lift_real hn]
    exact ⟨fun e => (hc.pow_right 2).dvd_of_dvd_mul_left (h2.dvd_of_dvd_mul_left e),
      fun e => dvd_mul_of_dvd_right (dvd_mul_of_dvd_right e _) _⟩
  rw [← hr,← pure_iff h2,elem_power,star_pow,← hn.1.neg_pow,orderOf_dvd_iff_pow_eq_one]
  change X^k = Y^k ↔ Z^k = 1
  rw [← hx,mul_pow]
  exact ⟨fun e => (hu.pow k).mul_right_cancel (e.symm.trans (one_mul _).symm),
    fun e => by rw [e,one_mul]⟩


theorem strong_divisibility {v : Seed} (hv : start v) {i k l A B C : ℕ}
    (ha : Lift v i k A) (hb : Lift v i l B) (hc : Lift v i (k.gcd l) C) :
    A.gcd B = C := by
  apply Nat.dvd_antisymm
  · have h := lift_coprime hv ha
    have hd := Nat.gcd_dvd_left A B
    obtain ⟨o,e⟩ := order_test hv i (h.1.of_dvd_left hd) (h.2.of_dvd_left hd)
    exact (e _ _ hc).mpr (Nat.dvd_gcd ((e _ _ ha).mp hd) ((e _ _ hb).mp (Nat.gcd_dvd_right A B)))
  · have h := lift_coprime hv hc
    obtain ⟨o,e⟩ := order_test hv i h.1 h.2
    have hd := (e _ _ hc).mp (dvd_refl C)
    exact Nat.dvd_gcd ((e _ _ ha).mpr (hd.trans (Nat.gcd_dvd_left k l)))
      ((e _ _ hb).mpr (hd.trans (Nat.gcd_dvd_right k l)))

/-- Both designated terms exist. Their gcd is itself the unique designated
term at the gcd of the exponents. -/
theorem gcd_lift {v : Seed} (hv : start v) (i : ℕ) {k l : ℕ} (hk : Odd k) (hl : Odd l) :
    ∃ A B, Lift v i k A ∧ Lift v i l B ∧ Lift v i (k.gcd l) (A.gcd B) := by
  obtain ⟨A,ha,_⟩ := has_lift hv i hk
  obtain ⟨B,hb,_⟩ := has_lift hv i hl
  obtain ⟨C,hc,_⟩ := has_lift hv i (hk.of_dvd_nat (Nat.gcd_dvd_left k l))
  exact ⟨A,B,ha,hb,(strong_divisibility hv ha hb hc).symm ▸ hc⟩

end Golden.Powers
