import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.IntervalCases

/-! The five-neighbour dichotomy in integer congruences. The coefficient of the
member has order three and, by reversing all member labels if necessary, can
be represented by q when the modulus is 3*q. The prime density input is separate. -/
namespace Golden.Neighbours
open Finset

def Hit (q x : ℤ) : Prop := ∃ u : ℤ, 3*q ∣ x + q*u

theorem hit_iff (q x : ℤ) : Hit q x ↔ q ∣ x := by
  constructor
  · rintro ⟨u, z, hz⟩
    exact ⟨3*z-u, by linarith⟩
  · rintro ⟨u,rfl⟩
    exact ⟨-u, 0, by ring⟩

theorem cancel {q x r : ℤ} (hq : q ≠ 0) (h : 3*q ∣ 3*x + q*r) :
    Hit q x ↔ 3 ∣ r := by
  rw [hit_iff]
  obtain ⟨z,hz⟩ := h
  constructor
  · rintro ⟨a,ha⟩
    refine ⟨z-a, mul_left_cancel₀ hq ?_⟩
    linarith
  · rintro ⟨a,ha⟩
    rw [ha] at hz
    exact ⟨z-a, by linarith⟩

def residual (D : ℤ) (a : Fin 5 → ℤ) (S : Finset (Fin 5)) :=
  D - ∑ i ∈ S, 2*a i

theorem add_neighbours {q c D : ℤ} (a u : Fin 5 → ℤ)
    (hc : 3*q ∣ 2*c) (hD : D = c + ∑ i, a i)
    (hu : ∀ i, 3*q ∣ (D-2*a i) + q*u i) :
    3*q ∣ 3*D + q * ∑ i, u i := by
  have hs := Finset.dvd_sum (s := (univ : Finset (Fin 5)))
    (f := fun i => (D-2*a i) + q*u i) (fun i _ => hu i)
  rw [sum_add_distrib, sum_sub_distrib, sum_const, card_univ, Fintype.card_fin,
      nsmul_eq_mul, ← mul_sum, ← mul_sum] at hs
  convert dvd_sub hs hc using 1
  rw [hD]
  push_cast
  ring

/-- A group S is reached precisely when (1 - |S|) times the oriented
sum of neighbour answers is zero modulo three. -/
theorem five {q c D : ℤ} (a u : Fin 5 → ℤ)
    (hq : q ≠ 0) (hc : 3*q ∣ 2*c) (hD : D = c + ∑ i, a i)
    (hu : ∀ i, 3*q ∣ (D-2*a i) + q*u i) (S : Finset (Fin 5)) :
    Hit q (residual D a S) ↔ 3 ∣ (1-(S.card : ℤ)) * ∑ i, u i := by
  apply cancel hq
  have hd := dvd_mul_of_dvd_right (add_neighbours a u hc hD hu) (1-(S.card : ℤ))
  have hx : q ∣ ∑ i ∈ S, (D-2*a i) :=
    dvd_sum fun i _ => (hit_iff q _).mp ⟨u i, hu i⟩
  have ht := mul_dvd_mul_left (3 : ℤ) hx
  convert dvd_add hd ht using 1
  unfold residual
  rw [sum_sub_distrib, sum_const, nsmul_eq_mul]
  ring

theorem five_cases {n u : ℤ} (hn : 0 ≤ n) (h5 : n ≤ 5) :
    3 ∣ (1-n)*u ↔ 3 ∣ u ∨ n = 1 ∨ n = 4 := by
  interval_cases n <;> norm_num <;> omega

end Golden.Neighbours
#print axioms Golden.Neighbours.hit_iff
#print axioms Golden.Neighbours.cancel
#print axioms Golden.Neighbours.add_neighbours
#print axioms Golden.Neighbours.five
#print axioms Golden.Neighbours.five_cases
