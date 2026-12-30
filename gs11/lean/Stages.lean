import Signs
import Mathlib.Tactic.FinCases

/-! GS11. Local occurrence, and the 3-part of the sign and unit test. -/
namespace Golden.Density
open Golden.Powers

/-- It suffices to rule out prime divisors of the order deficit. -/
theorem exact_order {G : Type} [CommMonoid G] {z : G} {n : ℕ}
    (hn : 0 < n) (hz : (z^2)^n = 1)
    (bad : ∀ q : ℕ, q.Prime → q ∣ n → (z^4)^(n/q) ≠ 1) :
    IsPrimitiveRoot (z^4) n := by
  have h : (z^4)^n = 1 := by
    rw [show (4 : ℕ) = 2*2 by rfl,pow_mul,pow_right_comm _ 2 n,hz,one_pow]
  have eq := orderOf_eq_of_pow_and_pow_div_prime hn h bad
  exact eq ▸ IsPrimitiveRoot.orderOf (z^4)

/-- An exponent-one version of the isolation test. -/
theorem at_base {p n : ℕ} [Fact p.Prime] {s : ZMod p} {v : Seed}
    (hs : s^2 = 5) (h4 : (4 : ZMod p) ≠ 0) (hv : ev (-s) v ≠ 0)
    (hn : 0 < n) (hz : ((2+s)^2)^n = 1)
    (bad : ∀ q : ℕ, q.Prime → q ∣ n → ((2+s)^4)^(n/q) ≠ 1) :
    occurs p v ↔ (ratio s v)^n = 1 := by
  let _ : NeZero n := ⟨hn.ne'⟩
  rw [occurs_iff hs h4 (exact_order hn hz bad) hv,hz,one_mul]

/-- For a generator g of order 2N, g^(2A) belongs to the subgroup generated
by g^(12x) iff gcd(N,6x) divides A. Use membership as a root test at d=N/J. -/
theorem gcd_test {G : Type} [CommMonoid G] {g : G} {N J d : ℕ}
    (hg : IsPrimitiveRoot g (2*N)) (hd : N = J*d) (hp : 0 < d) (A : ℕ) :
    (g^(2*A))^d = 1 ↔ J ∣ A := by
  rw [← pow_mul,hg.pow_eq_one_iff_dvd,hd,mul_assoc,Nat.mul_dvd_mul_iff_left (by decide : 0 < 2)]
  exact Nat.mul_dvd_mul_iff_right hp

/-- Here x is the 3-adic unit part of the exponent of phi and y is the
weighted signed sum. The test only applies when 3^(h+1) divides p-1. -/
def pass (h : ℕ) (x y : ℤ) (a : Fin 3) : Prop :=
  (3:ℤ)^(h+1) ∣ y + (3+2*(a.val:ℤ)) * (3^h*x)

theorem lower_digit {h : ℕ} {x y : ℤ} {a : Fin 3} (ha : pass h x y a) :
    (3:ℤ)^h ∣ y := by
  have h1 : (3:ℤ)^h ∣ y + (3+2*(a.val:ℤ)) * (3^h*x) :=
    dvd_trans (pow_dvd_pow 3 (Nat.le_succ h)) ha
  exact (dvd_add_left (dvd_mul_of_dvd_right (dvd_mul_right _ _) _)).mp h1

theorem next_digit (h : ℕ) (x z : ℤ) (a : Fin 3) :
    pass h x (3^h*z) a ↔ (3:ℤ) ∣ z + (3+2*(a.val:ℤ))*x := by
  unfold pass
  rw [pow_succ,show (3:ℤ)^h*z + (3+2*(a.val:ℤ)) * (3^h*x) =
    (3:ℤ)^h * (z + (3+2*(a.val:ℤ))*x) by ring]
  exact Int.mul_dvd_mul_iff_left (by positivity)

/-- For every surviving sign exactly one of its three units survives. -/
theorem unique_digit (h : ℕ) (x y : ℤ) (hx : ¬ (3:ℤ) ∣ x) :
    (∃! a, pass h x y a) ↔ (3:ℤ)^h ∣ y := by
  constructor
  · rintro ⟨a,ha,_⟩
    exact lower_digit ha
  · rintro ⟨z,rfl⟩
    have some_digit : ∃ a, pass h x (3^h*z) a := by
      by_cases h0 : (3:ℤ) ∣ z
      · exact ⟨0,(next_digit ..).mpr (by norm_num; omega)⟩
      by_cases h1 : (3:ℤ) ∣ z + 5*x
      · exact ⟨1,(next_digit ..).mpr (by norm_num; omega)⟩
      exact ⟨2,(next_digit ..).mpr (by norm_num; rcases (show x%3 = 1 ∨ x%3 = 2 by omega) with h|h <;> omega)⟩
    obtain ⟨a,ha⟩ := some_digit
    refine ⟨a,ha,?_⟩
    intro b hb
    rw [next_digit] at ha hb
    fin_cases a <;> fin_cases b <;> norm_num at * <;> omega

theorem cube_shift (h t : ℕ) (x y : ℤ) (a : Fin 3) :
    pass (t+h) x (3^t*y) a ↔ pass h x y a := by
  unfold pass
  rw [Nat.add_assoc,pow_add,pow_add _ t h,show (3:ℤ)^t*y+(3+2*(a.val:ℤ))*(3^t*3^h*x) =
    3^t*(y+(3+2*(a.val:ℤ))*(3^h*x)) by ring]
  exact Int.mul_dvd_mul_iff_left (by positivity)

theorem early_zero {h t : ℕ} (ht : h < t) (x y : ℤ)
    (hx : ¬ (3:ℤ) ∣ x) (a : Fin 3) :
    pass h x (3^t*y) a ↔ a = 0 := by
  have hz : pass h x (3^t*y) 0 := by
    unfold pass
    refine dvd_add (dvd_mul_of_dvd_left (pow_dvd_pow 3 ht) _) ?_
    norm_num
    rw [pow_succ',← mul_assoc]
    exact dvd_mul_right _ _
  have hu := (unique_digit h x (3^t*y) hx).mpr (lower_digit hz)
  exact ⟨fun ha => hu.unique ha hz,fun e => e.symm ▸ hz⟩

/-- Collapse the full grid to its surviving signs, allowing any other tests B. -/
theorem sole_pair {I : Type} (B : I → Prop) (Y : I → ℤ) (h : ℕ)
    (x : ℤ) (hx : ¬ (3:ℤ) ∣ x) :
    (∃! z : I × Fin 3, B z.1 ∧ pass h x (Y z.1) z.2) ↔
    (∃! i, B i ∧ (3:ℤ)^h ∣ Y i) := by
  constructor
  · rintro ⟨⟨i,a⟩,⟨hi,ha⟩,hu⟩
    refine ⟨i,⟨hi,lower_digit ha⟩,?_⟩
    rintro j ⟨hj,hj'⟩
    obtain ⟨b,hb,_⟩ := (unique_digit h x (Y j) hx).mpr hj'
    exact congrArg Prod.fst (hu (j,b) ⟨hj,hb⟩)
  · rintro ⟨i,⟨hi,hz⟩,hu⟩
    obtain ⟨a,ha,he⟩ := (unique_digit h x (Y i) hx).mpr hz
    refine ⟨(i,a),⟨hi,ha⟩,?_⟩
    rintro ⟨j,b⟩ ⟨hj,hb⟩
    have eq : j = i := hu j ⟨hj,lower_digit hb⟩
    subst j
    exact Prod.ext rfl (he b hb)

end Golden.Density

namespace Golden.Density
open Golden.Powers
/-- The full local test of GS11. The two exponent identities are given in the
cyclic group with generator g. The result is about divisibility of an actual term. -/
theorem occurrence_gcd {p N x A : ℕ} [Fact p.Prime] {s g : ZMod p} {v : Seed}
    (hs : s^2 = 5) (h4 : (4 : ZMod p) ≠ 0) (hv : ev (-s) v ≠ 0)
    (hn : 0 < N) (hg : IsPrimitiveRoot g (2*N))
    (hx : (2+s)^4 = g^(12*x)) (ha : (2+s)^2 * ratio s v = g^(2*A)) :
    occurs p v ↔ Nat.gcd N (6*x) ∣ A := by
  let J := Nat.gcd N (6*x)
  let d := N / J
  have eq : N = J*d := (Nat.mul_div_cancel' (Nat.gcd_dvd_left N (6*x))).symm
  have hd : 0 < d := Nat.pos_of_ne_zero (fun he => by rw [he,mul_zero] at eq; omega)
  have hroot : IsPrimitiveRoot ((2+s)^4) d := by
    have e : orderOf ((2+s)^4) = d := by
      rw [hx,IsOfFinOrder.orderOf_pow _ _ (hg.isOfFinOrder (by positivity)),←hg.eq_orderOf,
        show 12*x = 2*(6*x) by ring,Nat.gcd_mul_left,Nat.mul_div_mul_left _ _ (by decide)]
    exact e ▸ IsPrimitiveRoot.orderOf ((2+s)^4)
  let _ : NeZero d := ⟨hd.ne'⟩
  rw [occurs_iff hs h4 hroot hv,← mul_pow,ha,gcd_test hg eq hd]

end Golden.Density
