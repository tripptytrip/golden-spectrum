import Golden.Fixed
import Mathlib.NumberTheory.Zsqrtd.Basic

/-! Common divisors of two different affine subsequences of the family starting at 59. -/
namespace Golden.Affine

local instance : Zsqrtd.Nonsquare 5 := by
  constructor
  intro n h
  by_cases h' : n < 3
  · nlinarith
  · nlinarith

abbrev R := Zsqrtd (↑(5 : ℕ) : ℤ)
def x : R := ⟨9,4⟩
def y : R := ⟨9,-4⟩
def P : R := 59-y
def Q : R := 59-x
def X : R := x^2

theorem zero_relation (i : ℕ) :
    (term (3,2) i : R) ∣ P * X^(i+1) - Q := by
  have e := diag59 x y (by decide) (by decide) (i+1)
  have f := diag59 y x (by decide) (by decide) (i+1)
  have h : x^(i+1) * y^(i+1) = 1 := by rw [← mul_pow, show x*y=1 by decide,one_pow]
  change (a59 (i+1) : R) ∣ _
  refine ⟨(x-y)*x^(i+1),?_⟩
  unfold P Q X
  rw [pow_right_comm,sq]
  linear_combination x^(i+1)*f - x^(i+1)*e + (59-x)*h

def obstruction (a b c d : ℕ) : R :=
  Q^c * P^a * X^(a*(d+1)) - Q^a * P^c * X^(c*(b+1))

theorem common (a b c d n : ℕ) :
    ((Nat.gcd (term (3,2) (a*n+b)) (term (3,2) (c*n+d)) : ℕ) : R) ∣
        obstruction a b c d := by
  let g := Nat.gcd (term (3,2) (a*n+b)) (term (3,2) (c*n+d))
  have lift (i k : ℕ) (hg : g ∣ term (3,2) i) :
      (g : R) ∣ (P * X^(i+1))^k - Q^k := by
    have h : (g : R) ∣ (term (3,2) i : R) := by
      obtain ⟨l,hl⟩ := hg
      rw [hl,Nat.cast_mul]
      exact dvd_mul_right _ _
    exact (h.trans (zero_relation i)).trans (sub_dvd_pow_sub_pow _ _ k)
  have h₁ := dvd_mul_of_dvd_right (lift (a*n+b) c (Nat.gcd_dvd_left _ _)) (P^a * X^(a*(d+1)))
  have h₂ := dvd_mul_of_dvd_right (lift (c*n+d) a (Nat.gcd_dvd_right _ _)) (P^c * X^(c*(b+1)))
  have e :
      P^c * X^(c*(b+1)) * (P * X^(c*n+d+1))^a =
      P^a * X^(a*(d+1)) * (P * X^(a*n+b+1))^c := by
    rw [mul_pow, mul_pow, ← pow_mul, ← pow_mul]
    ring
  have he := dvd_sub h₂ h₁
  rw [mul_sub, mul_sub, e] at he
  unfold obstruction
  convert he using 1
  ring

def red : R →+* ZMod 11 := Zsqrtd.lift ⟨4,by decide⟩

theorem distinct_slope (a b c d : ℕ) (h : a < c) : obstruction a b c d ≠ 0 := by
  let _ : Fact (Nat.Prime 11) := ⟨by decide⟩
  obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le h.le
  have hk : k ≠ 0 := by omega
  intro hn
  have eq := sub_eq_zero.mp hn
  have h' : Q^k * X^(a*(d+1)) = P^k * X^((a+k)*(b+1)) := by
    apply mul_left_cancel₀ (mul_ne_zero (pow_ne_zero a (show Q ≠ 0 by decide))
      (pow_ne_zero a (show P ≠ 0 by decide)))
    rw [pow_add,pow_add] at eq
    linear_combination eq
  have he := congrArg red h'
  rw [map_mul,map_mul,map_pow,map_pow,map_pow,map_pow,show red P = 0 by decide,
    zero_pow hk,zero_mul] at he
  exact (mul_ne_zero (pow_ne_zero _ (show red Q ≠ 0 by decide))
    (pow_ne_zero _ (show red X ≠ 0 by decide))) he

theorem nonzero (a b c d : ℕ) (ha : 0 < a) (he : (a,b) ≠ (c,d)) :
    obstruction a b c d ≠ 0 := by
  rcases lt_trichotomy a c with h|h|h
  · exact distinct_slope a b c d h
  · subst c
    intro hn
    have eq := mul_left_cancel₀ (mul_ne_zero (pow_ne_zero a (show Q ≠ 0 by decide))
      (pow_ne_zero a (show P ≠ 0 by decide))) (sub_eq_zero.mp hn)
    have inj := (pow_right_strictMono₀ (show 1 < X by decide)).injective eq
    have hb := Nat.eq_of_mul_eq_mul_left ha inj
    exact he (Prod.ext rfl (Nat.succ.inj hb).symm)
  · intro hn
    exact distinct_slope c d a b h (sub_eq_zero.mpr (sub_eq_zero.mp hn).symm)

def bound (a b c d : ℕ) : ℕ :=
  Nat.gcd (obstruction a b c d).re.natAbs (obstruction a b c d).im.natAbs

theorem bound_pos (a b c d : ℕ) (ha : 0 < a) (he : (a,b) ≠ (c,d)) :
    0 < bound a b c d := by
  have ho := nonzero a b c d ha he
  by_contra! hn
  apply ho
  unfold bound at hn
  have hr := Nat.gcd_eq_zero_iff.mp (Nat.eq_zero_of_le_zero hn)
  ext <;> simp only [Zsqrtd.re_zero,Zsqrtd.im_zero] <;> omega

theorem fixed_divisor (a b c d n : ℕ) :
    Nat.gcd (term (3,2) (a*n+b)) (term (3,2) (c*n+d)) ∣ bound a b c d := by
  obtain ⟨z,hz⟩ := common a b c d n
  unfold bound
  rw [hz]
  simp only [Zsqrtd.re_mul,Zsqrtd.im_mul,Zsqrtd.re_natCast,Zsqrtd.im_natCast,
    mul_zero,zero_mul,add_zero,Int.natAbs_mul, Int.natAbs_natCast]
  exact Nat.dvd_gcd (dvd_mul_right _ _) (dvd_mul_right _ _)

end Golden.Affine

namespace Golden
open Affine

theorem affine_gcd59 (a b c d : ℕ) (ha : 0 < a) (he : (a,b) ≠ (c,d)) :
    ∃ B : ℕ, 0 < B ∧ ∀ n, Nat.gcd (term (3,2) (a*n+b)) (term (3,2) (c*n+d)) ∣ B :=
  ⟨bound a b c d, bound_pos a b c d ha he, fixed_divisor a b c d⟩

theorem no_affine_division59 (a b c d : ℕ) (ha : 0 < a) (he : (a,b) ≠ (c,d)) :
    ∃ N, ∀ n > N, ¬ term (3,2) (a*n+b) ∣ term (3,2) (c*n+d) := by
  obtain ⟨B,hB,h⟩ := affine_gcd59 a b c d ha he
  refine ⟨B,fun n hn hd => ?_⟩
  have hl := Nat.le_of_dvd hB (h n)
  rw [Nat.gcd_eq_left hd] at hl
  have e : a*n+b ≤ term (3,2) (a*n+b) := (increasing (3,2) (by decide)).id_le _
  have := Nat.mul_le_mul_right n ha
  omega

theorem coprime_invariant59 (n : ℕ) : Nat.Coprime (term (3,2) n) 2420 := by
  apply Nat.coprime_of_dvd
  intro p hp hd hf
  let _ : Fact p.Prime := ⟨hp⟩
  have h₁ : (a59 (n+1) : ZMod p) = 0 := (CharP.cast_eq_zero_iff _ p _).mpr hd
  have h₂ : (2420 : ZMod p) = 0 := by
    simpa using (CharP.cast_eq_zero_iff (ZMod p) p 2420).mpr hf
  have h := congrArg (fun m : ℕ => (m : ZMod p)) (inv59 (n+1))
  push_cast at h
  exact consecutive59 (q := p) (n+1) ⟨h₁,by simpa [h₁,h₂] using h⟩

theorem doubling59 (n : ℕ) : Nat.Coprime (term (3,2) n) (term (3,2) (2*n+1)) := by
  have h := fixed_divisor 1 0 2 1 n
  rw [one_mul,add_zero,show bound 1 0 2 1 = 19360 by decide] at h
  have hh := (coprime_invariant59 n).pow_right 3
  have e := Nat.dvd_trans h (show (19360 : ℕ) ∣ 2420^3 by decide)
  have hg := Nat.dvd_gcd (Nat.gcd_dvd_left _ _) e
  rw [hh.gcd_eq_one] at hg
  exact Nat.dvd_one.mp hg

end Golden
