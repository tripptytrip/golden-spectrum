import Example

namespace Golden.Powers

local instance : Fact (Nat.Prime 709) := ⟨small_709⟩
local instance : Fact (Nat.Prime 3) := ⟨by decide⟩
theorem prime22129 : Nat.Prime 22129 := by norm_num
local instance : Fact (Nat.Prime 22129) := ⟨prime22129⟩
local instance : Fact (Nat.Prime 461) := ⟨by norm_num⟩

def s22129 : ZMod 22129 := 12438

theorem root22129 : IsPrimitiveRoot ((2+s22129)^4) 922 := by
  let a := (2+s22129)^4
  have h₁ : orderOf (a^2) = 461 := orderOf_eq_prime (by decide) (by decide)
  have h₂ : 461 ∣ orderOf a := h₁ ▸ orderOf_pow_dvd (x := a) 2
  have h₃ : orderOf a ∣ 922 := orderOf_dvd_of_pow_eq_one (by decide)
  have h₄ : orderOf a ≠ 461 := by
    intro e
    have h := pow_orderOf_eq_one a
    rw [e] at h
    exact (by decide : a^461 ≠ 1) h
  have h₅ := Nat.le_of_dvd (by decide : 0 < 922) h₃
  have h₆ : 0 < orderOf a := Nat.pos_of_dvd_of_pos h₃ (by decide)
  have e : orderOf a = 922 := by omega
  rw [← e]
  exact IsPrimitiveRoot.orderOf _

theorem hit709_A {v w : Seed} (h : v = (17,4) ∨ v = (14,9)) {k c a : ℕ}
    (e : power v k = scale c (point w a)) : occurs 709 w := by
  rcases h with rfl|rfl
  · exact source_branch e
  · have hn : ev (-s709) (14,9) ≠ 0 := by decide
    rw [powered_iff (show s709^2 = 5 by decide) (by decide) root709 hn e]
    have eq : (ratio s709 (14,9))^59 = 1 := by
      rw [ratio,div_pow,div_pow,div_eq_iff (pow_ne_zero _ (pow_ne_zero _ hn))]
      decide
    rw [show ((2+s709)^2)^59 = 1 by decide,eq,one_pow,one_mul]

theorem hit709_B {v w : Seed} (h : v = (6,7) ∨ v = (23,8)) {k c a : ℕ}
    (e : power v k = scale c (point w a)) : occurs 709 w ↔ 3 ∣ k := by
  rcases h with rfl|rfl
  · exact other_branch e
  · have hn : ev (-s709) (23,8) ≠ 0 := by decide
    rw [powered_iff (show s709^2 = 5 by decide) (by decide) root709 hn e]
    have eq : (ratio s709 (23,8))^59 = 227 := by
      rw [ratio,div_pow,div_pow,div_eq_iff (pow_ne_zero _ (pow_ne_zero _ hn))]
      decide
    have ho : orderOf (227 : ZMod 709) = 3 := orderOf_eq_prime (by decide) (by decide)
    rw [show ((2+s709)^2)^59 = 1 by decide,one_mul,eq,← orderOf_dvd_iff_pow_eq_one,ho]

theorem hit22129_A {v w : Seed} (h : v = (17,4) ∨ v = (14,9)) {k c a : ℕ}
    (e : power v k = scale c (point w a)) : occurs 22129 w ↔ Odd k := by
  have hn : ev (-s22129) v ≠ 0 := by rcases h with rfl|rfl <;> decide
  rw [powered_iff (show s22129^2 = 5 by decide) (by decide) root22129 hn e]
  have eq : (ratio s22129 v)^922 = -1 := by
    rw [ratio,div_pow,div_pow,div_eq_iff (pow_ne_zero _ (pow_ne_zero _ hn))]
    rcases h with rfl|rfl <;> decide
  rw [show ((2+s22129)^2)^922 = -1 by decide,eq]
  rcases Nat.even_or_odd k with ev|od
  · rw [ev.neg_one_pow,mul_one]
    exact iff_of_false (by decide) (Nat.not_odd_iff_even.mpr ev)
  · rw [od.neg_one_pow,neg_mul_neg,one_mul]
    exact iff_of_true rfl od

theorem hit22129_B {v w : Seed} (h : v = (6,7) ∨ v = (23,8)) {k c a : ℕ}
    (e : power v k = scale c (point w a)) : ¬ occurs 22129 w := by
  have hn : ev (-s22129) v ≠ 0 := by rcases h with rfl|rfl <;> decide
  rw [powered_iff (show s22129^2 = 5 by decide) (by decide) root22129 hn e]
  have eq : (ratio s22129 v)^922 = 1 := by
    rw [ratio,div_pow,div_pow,div_eq_iff (pow_ne_zero _ (pow_ne_zero _ hn))]
    rcases h with rfl|rfl <;> decide
  rw [eq,one_pow,mul_one]
  decide

theorem starts209 :
    start (17,4) ∧ start (14,9) ∧ start (6,7) ∧ start (23,8) ∧
    label (17,4) = 209 ∧ label (14,9) = 209 ∧
    label (6,7) = 209 ∧ label (23,8) = 209 ∧
    term (17,4) 0 = 709 ∧ term (14,9) 1 = 22129 := by decide

end Golden.Powers
