import Std

/- An exact result on the count variables of a calibrated, pooled predictor.
   All rational coefficients may be multiplied by a common positive denominator.
   r is the number of duplicated links and z is the number of omitted links. -/
namespace Moves

def value (a b c e m d l : Int) := a*m - b*m*m - c*d*d - e*l

/- A subset of the legal local comparisons. When a link is unread, either
   measurement may be added. For a duplicated link, either may be removed. -/
def singleStable (a b c e m d l : Int) :=
  ∀ i : Int, (i = 1 ∧ m < l ∨ i = -1 ∧ -m < l) →
    value a b c e (m+i) (d+1) (l-1) ≤ value a b c e m d l ∧
    value a b c e (m+i) (d-1) (l-1) ≤ value a b c e m d l

/- With coverage exact, each link can be moved to the other specimen. -/
def exchangeStable (n c d : Int) :=
  (d < n → -c*(d+2)*(d+2) ≤ -c*d*d) ∧
  (-n < d → -c*(d-2)*(d-2) ≤ -c*d*d)

theorem covered (a b c e r z d : Int) (hr : 0 ≤ r) (hz : 0 ≤ z)
    (hb : 0 ≤ b) (hp : a+b+c < e) (hm : -a+b+c < e)
    (stop : singleStable a b c e (r-z) d (r+z)) : r = 0 ∧ z = 0 := by
  by_cases h : r ≤ z
  · by_cases zero : z = 0
    · omega
    obtain ⟨u,v⟩ := stop 1 (by omega)
    have sign := Int.mul_nonpos_of_nonneg_of_nonpos hb (show r-z ≤ 0 by omega)
    unfold value at u v
    grind
  · obtain ⟨u,v⟩ := stop (-1) (by omega)
    have sign := Int.mul_nonneg hb (show 0 ≤ r-z by omega)
    unfold value at u v
    grind

theorem balanced (n c d : Int) (hn : 0 ≤ n) (hc : 0 < c)
    (stop : exchangeStable n c d) : -1 ≤ d ∧ d ≤ 1 := by
  obtain ⟨u,v⟩ := stop
  constructor
  · apply Classical.byContradiction
    intro h
    have := u (by omega)
    have := Int.mul_pos hc (show 0 < -d-1 by omega)
    grind
  · apply Classical.byContradiction
    intro h
    have := v (by omega)
    have := Int.mul_pos hc (show 0 < d-1 by omega)
    grind

theorem concentrated (n c d : Int) (lo : -n ≤ d) (hi : d ≤ n) (hc : c < 0)
    (stop : exchangeStable n c d) : d = -n ∨ d = n := by
  apply Classical.byContradiction
  intro h
  have a := stop.1 (by omega)
  have b := stop.2 (by omega)
  grind

theorem localShape (n a b c e r z d : Int) (hr : 0 ≤ r) (hz : 0 ≤ z)
    (lo : -n ≤ d) (hi : d ≤ n) (hb : 0 ≤ b) (hp : a+b+c < e) (hm : -a+b+c < e)
    (stop : singleStable a b c e (r-z) d (r+z))
    (paired : r = 0 → z = 0 → exchangeStable n c d) :
    r = 0 ∧ z = 0 ∧ (0 < c → -1 ≤ d ∧ d ≤ 1) ∧ (c < 0 → d = -n ∨ d = n) := by
  obtain ⟨u,v⟩ := covered a b c e r z d hr hz hb hp hm stop
  exact ⟨u,v, fun hc => balanced n c d (by omega) hc (paired u v),
    fun hc => concentrated n c d lo hi hc (paired u v)⟩

/- q is the numerator of p = q/4. Population scores scaled by 192 n(n-1). -/
theorem ideal (n q : Int) (hn : 6 ≤ n) (hq : 1 ≤ q ∧ q ≤ 3) :
    let a := (32-9*q)*(n-1)
    let b := 24+3*q
    let c := 12*(q-2)
    let e := (48-9*q)*(n-2)
    0 ≤ b ∧ a+b+c < e ∧ -a+b+c < e := by
  have : q = 1 ∨ q = 2 ∨ q = 3 := by omega
  rcases this with rfl | rfl | rfl <;> dsimp <;> omega

/- Exactly matching *differences* on complementary masks. -/
def hitScaled (n q d : Int) :=
  (192-24*q)*n*(n-1) + 12*(q-2)*(n*n-d*d)

theorem sameChanges (n q d f : Int) :
    hitScaled n q d - hitScaled n q f =
    (-12*(q-2)*d*d) - (-12*(q-2)*f*f) := by
  unfold hitScaled
  grind

end Moves

#print axioms Moves.covered
#print axioms Moves.balanced
#print axioms Moves.concentrated
#print axioms Moves.localShape
#print axioms Moves.ideal
#print axioms Moves.sameChanges
