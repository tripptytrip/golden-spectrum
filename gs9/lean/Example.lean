import Signature
import Mathlib.Tactic.NormNum.Prime

/-! The first odd label with two distinct prime divisors is 209.
A concrete difference persists on infinitely many odd exponents. -/
namespace Golden.Powers

theorem small_709 : Nat.Prime 709 := by norm_num

local instance : Fact (Nat.Prime 709) := ⟨small_709⟩
local instance : Fact (Nat.Prime 59) := ⟨by norm_num⟩
local instance : Fact (Nat.Prime 3) := ⟨by decide⟩

def s709 : ZMod 709 := 341

theorem root709 : IsPrimitiveRoot ((2+s709)^4) 59 := by
  have h : orderOf ((2+s709)^4) = 59 := orderOf_eq_prime (by decide) (by decide)
  rw [← h]
  exact IsPrimitiveRoot.orderOf _

theorem other_branch {w : Seed} {k c a : ℕ}
    (e : power (6,7) k = scale c (point w a)) :
    occurs 709 w ↔ 3 ∣ k := by
  have hn : ev (-s709) (6,7) ≠ 0 := by decide
  rw [powered_iff (show s709^2 = 5 by decide) (by decide) root709 hn e]
  rw [show ((2+s709)^2)^59 = 1 by decide,one_mul]
  have eq : (ratio s709 (6,7))^59 = 481 := by
    rw [ratio,div_pow,div_pow,div_eq_iff (pow_ne_zero _ (pow_ne_zero _ hn))]
    decide
  have ho : orderOf (481 : ZMod 709) = 3 := orderOf_eq_prime (by decide) (by decide)
  rw [eq,← orderOf_dvd_iff_pow_eq_one,ho]

theorem source_branch {w : Seed} {k c a : ℕ}
    (e : power (17,4) k = scale c (point w a)) : occurs 709 w := by
  have hn : ev (-s709) (17,4) ≠ 0 := by decide
  rw [powered_iff (show s709^2 = 5 by decide) (by decide) root709 hn e]
  rw [show ((2+s709)^2)^59 = 1 by decide,
    show (ratio s709 (17,4))^59 = 1 by
      rw [ratio,div_pow,div_pow,div_eq_iff (pow_ne_zero _ (pow_ne_zero _ hn))]
      decide,one_pow,one_mul]

theorem same_label_different_hits :
    start (17,4) ∧ U (17,4) = 709 ∧ label (17,4) = 209 ∧
    start (631913,10352) ∧ start (739223,171856) ∧
    label (631913,10352) = 209^5 ∧ label (739223,171856) = 209^5 ∧
    occurs 709 (631913,10352) ∧ ¬occurs 709 (739223,171856) := by
  refine ⟨by decide,rfl,rfl,by decide,by decide,rfl,rfl,?_,?_⟩
  · exact source_branch (k := 5) (c := 1) (a := 2) rfl
  · rw [other_branch (k := 5) (c := 1) (a := 1) (w := (739223,171856)) rfl]
    decide

end Golden.Powers
