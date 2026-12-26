import Std

namespace Panels

/- At 75 percent even and a price of one third, loss over a balanced
   complement in units of 1 / (48 n (n-1)). s is excess unread slots
   relative to n, d is the difference in unread counts, z is omissions. -/
def penalty (n s d z : Int) :=
  6*s*s + (7-4*n)*s + 3*(d*d - n%2) + 9*z*(z-1) + 6*(n-2)*z

private theorem square (s : Int) (hs : s ≠ 0) : 0 < s*s := by
  by_cases h : 0 < s
  · exact Int.mul_pos h h
  have hn : 0 < -s := by omega
  have := Int.mul_pos hn hn
  grind

theorem exactOptimum (n s d z v : Int) (hn : 3 ≤ n) (hz : 0 ≤ z) (hs : s ≤ z)
    (parity : d = n+s-2*v) :
    0 ≤ penalty n s d z ∧
    (penalty n s d z = 0 ↔ s = 0 ∧ z = 0 ∧ d*d = n%2) := by
  have nn : 0 ≤ d*d := by
    by_cases h : d = 0
    · simp [h]
    have := square d h
    omega
  have pz : 0 ≤ z*(z-1) := by
    by_cases h : z = 0
    · simp [h]
    exact Int.mul_nonneg hz (by omega)
  have cz := Int.mul_nonneg (show 0 ≤ n-2 by omega) hz
  unfold penalty
  rw [Int.mul_assoc, Int.mul_assoc 9, Int.mul_assoc 6 (n-2)]
  by_cases he : s = 0
  · subst s
    have md : n%2 ≤ d*d := by
      by_cases h : d = 0
      · omega
      have := square d h
      omega
    have pos : z ≠ 0 → 0 < (n-2)*z := fun h => Int.mul_pos (by omega) (by omega)
    simp only [Int.mul_zero]
    constructor
    · omega
    constructor
    · intro eq
      by_cases h : z = 0
      · simp [h] at eq ⊢; omega
      have := pos h
      omega
    · rintro ⟨_,rfl,hd⟩
      simp [hd]
  have sq := square s he
  by_cases neg : s < 0
  · have := Int.mul_nonneg_of_nonpos_of_nonpos (show 7-4*n ≤ 0 by omega) (show s ≤ 0 by omega)
    omega
  have lower := Int.mul_le_mul_of_nonneg_left hs (show 0 ≤ n-2 by omega)
  have good := Int.mul_nonneg (show 0 ≤ 2*n-5 by omega) (show 0 ≤ s by omega)
  have eq : (7-4*n)*s + 6*((n-2)*s) = (2*n-5)*s := by grind
  omega

/- One button on a complementary 100-link design. Removing one reading
   adds an omitted link, adding one reading adds a repeat. -/
theorem blocked (d direction : Int) (hd : -33 ≤ d ∧ d ≤ 33)
    (step : direction = 1 ∨ direction = -1) :
    penalty 100 0 d 0 < penalty 100 1 (d+direction) 1 ∧
    penalty 100 0 d 0 < penalty 100 (-1) (d+direction) 0 := by
  unfold penalty
  rcases step with rfl | rfl <;> grind

end Panels

#print axioms Panels.exactOptimum
#print axioms Panels.blocked
