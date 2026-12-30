import Golden.Return
import Mathlib.FieldTheory.Finite.Basic
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.NormNum.Prime

namespace Golden

def a59 := prepend (3,2)

theorem rec59 : Rec a59 := prep_rec prev59

theorem inv59 (n : ℕ) :
    a59 n ^ 2 + a59 (n+1)^2 = 18 * a59 n * a59 (n+1) + 2420 := by
  induction n with
  | zero => rfl
  | succ n ih =>
    change a59 (n+1) ^ 2 + a59 (n+2)^2 = 18 * a59 (n+1) * a59 (n+2) + 2420
    linear_combination ih + a59 (n+2) * rec59 n - a59 n * rec59 n

theorem consecutive59 {q : ℕ} [Fact q.Prime] (n : ℕ) :
    ¬ ((a59 n : ZMod q) = 0 ∧ (a59 (n+1) : ZMod q) = 0) := by
  induction n with
  | zero =>
    intro h
    have e : a59 0 = 1 := rfl
    simp [e] at h
  | succ n ih =>
    rintro ⟨h1,h2⟩
    change (a59 (n+2) : ZMod q) = 0 at h2
    have h := congrArg (fun m : ℕ => (m : ZMod q)) (rec59 n)
    push_cast at h
    exact ih ⟨by simpa [h1,h2] using h,h1⟩

theorem diag59 {K : Type} [CommRing K] (x y : K) (hs : x+y=18) (hp : x*y=1) (n : ℕ) :
    (a59 (n+1) : K) - y * a59 n = x^n * (59 - y) := by
  induction n with
  | zero =>
    rw [show a59 0 = 1 by rfl,show a59 1 = 59 by rfl]
    push_cast
    ring
  | succ n ih =>
    have h := congrArg (fun m : ℕ => (m : K)) (rec59 n)
    push_cast at h
    change (a59 (n+2) : K) - y * a59 (n+1) = x^(n+1) * (59-y)
    rw [pow_succ',mul_assoc,← ih]
    linear_combination h - (a59 (n+1) : K)*hs + (a59 n : K)*hp

/-- At an index one short of a multiple of q-1, q cannot be a divisor. -/
theorem fixed59_exclusion (i q : ℕ) (hq : Nat.Prime q) (hd : q ∣ term (3,2) i) :
    ¬ (q-1) ∣ (i+1) := by
  let _ : Fact q.Prime := ⟨hq⟩
  intro hdiv
  have hz : (a59 (i+1) : ZMod q) = 0 := (CharP.cast_eq_zero_iff _ q _).mpr hd
  let c : ZMod q := a59 (i+1+1)
  have hc : c ≠ 0 := fun h => consecutive59 (i+1) ⟨hz,h⟩
  have hs : c^2 = 2420 := by
    have h := congrArg (fun m : ℕ => (m : ZMod q)) (inv59 (i+1))
    push_cast at h
    simpa [hz] using h
  have h11 : (11 : ZMod q) ≠ 0 := by
    intro h
    have hc2 : c^2 = 0 := by rw [hs]; linear_combination 220*h
    exact hc (by simpa using hc2)
  have h2 : (2 : ZMod q) ≠ 0 := by
    intro h
    have hc2 : c^2 = 0 := by rw [hs]; linear_combination 1210*h
    exact hc (by simpa using hc2)
  let s : ZMod q := 2*c/11
  have hs0 : s ≠ 0 := div_ne_zero (mul_ne_zero h2 hc) h11
  have hs2 : s^2 = 80 := by
    unfold s
    field_simp
    linear_combination 4*hs
  let x := 9+s
  let y := 9-s
  have e1 : x+y = 18 := by unfold x y; ring
  have e2 : x*y = 1 := by unfold x y; linear_combination -hs2
  have hx : x ≠ 0 := by intro h; simp [h] at e2
  have hy : y ≠ 0 := by intro h; simp [h] at e2
  have power (z : ZMod q) (h : z ≠ 0) : z^(i+1)=1 := by
    obtain ⟨l,hl⟩ := hdiv
    rw [hl,pow_mul,ZMod.pow_card_sub_one_eq_one h,one_pow]
  have hxy := diag59 x y e1 e2 (i+1)
  have hyx := diag59 y x ((add_comm ..).trans e1) ((mul_comm ..).trans e2) (i+1)
  rw [power x hx,hz,mul_zero,sub_zero,one_mul] at hxy
  rw [power y hy,hz,mul_zero,sub_zero,one_mul] at hyx
  apply mul_ne_zero h2 hs0
  unfold y at hxy
  unfold x at hyx
  linear_combination hyx - hxy

theorem fixed59_explicit (k : ℕ) (B : ℕ) (i : ℕ)
    (hi : i+1 = B.factorial * k) (q : ℕ) (hq : Nat.Prime q)
    (hd : q ∣ term (3,2) i) : B+1 < q := by
  by_contra! h
  apply fixed59_exclusion i q hq hd
  rw [hi]
  exact dvd_mul_of_dvd_left (Nat.dvd_factorial (by have := hq.two_le; omega) (by omega)) _

end Golden
