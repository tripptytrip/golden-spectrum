import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! GS66. A row i contributes v i = i to the free digits or v i = 0
if fixed. Prefix sums start at row 1. Can is the subset-sum predicate. -/
namespace Golden.Gap

def s (v : ℕ → ℕ) : ℕ → ℕ
  | 0 => 0
  | i+1 => s v i + v (i+1)

def Can (v : ℕ → ℕ) : ℕ → ℕ → Prop
  | 0, d => d = 0
  | i+1, d => Can v i d ∨ ∃ t, Can v i t ∧ d = t + v (i+1)

def Choice (v : ℕ → ℕ) : Prop := ∀ i, v i = 0 ∨ v i = i

theorem mono (v : ℕ → ℕ) {a b : ℕ} (le : a ≤ b) : s v a ≤ s v b := by
  induction b with
  | zero => have h : a = 0 := by omega
            simp [h]
  | succ j ih =>
    by_cases h : a = j+1
    · exact le_of_eq (congrArg (s v) h)
    · have t := ih (by omega)
      rw [s]
      omega

theorem size (v : ℕ → ℕ) {n d : ℕ} (can : Can v n d) : d ≤ s v n := by
  induction n generalizing d with
  | zero => simpa [Can, s] using can
  | succ j ih =>
    rw [s]
    rw [Can] at can
    rcases can with a | ⟨t,ht,h⟩
    · have l := ih a
      omega
    · have l := ih ht
      omega

theorem truncate (v : ℕ → ℕ) (choice : Choice v) {n d k : ℕ} (can : Can v n d)
    (small : d ≤ k) : d ≤ s v k := by
  induction n generalizing d with
  | zero => simp [Can] at can; omega
  | succ j ih =>
    by_cases h : j+1 ≤ k
    · exact le_trans (size v can) (mono v h)
    rw [Can] at can
    rcases can with a | ⟨t,ht,he⟩
    · exact ih a small
    · have m := choice (j+1)
      have e : d = t := by omega
      rw [e] at small ⊢
      exact ih ht small

theorem initial (v : ℕ → ℕ) {g : ℕ}
    (low : ∀ j, 1 ≤ j → j < g → v j = j) (k : ℕ) (le : k < g) :
    2 * s v k = k*(k+1) := by
  induction k with
  | zero => simp [s]
  | succ i ih =>
    have h := ih (by omega)
    rw [s, low (i+1) (by omega) le]
    nlinarith

/-- Remove the two outer labels, then repeat. Their sum is g+d. -/
theorem paired (v : ℕ → ℕ) (choice : Choice v) {g d : ℕ}
    (cover : ∀ a b, g ≤ a → a < b → b ≤ d → a+b=g+d → v a ≠ 0 ∨ v b ≠ 0)
    (hg : 3 ≤ g) (b a : ℕ) (ag : g ≤ a) (ab : a ≤ b)
    (bd : b ≤ d) (eq : a+b = g+d) :
    2*s v (a-1) + 3*b ≤ 2*s v b + 3*a := by
  induction b generalizing a with
  | zero => omega
  | succ b ih =>
    have st : s v a = s v (a-1) + v a := by
      have e : a = a-1+1 := by omega
      exact by simpa only [← e] using (show s v (a-1+1) = s v (a-1) + v (a-1+1) by rw [s])
    by_cases eq' : a=b+1
    · have h := mono v (show a-1 ≤ b+1 by omega)
      omega
    have x := cover a (b+1) ag (by omega) bd eq
    have y := choice a
    have z := choice (b+1)
    rw [s]
    by_cases edge : a=b
    · subst b; omega
    · have t := ih (a+1) (by omega) (by omega) (by omega) (by omega)
      rw [Nat.add_sub_cancel] at t
      omega

/-- All labels below g are free. For each pair of fixed labels its
required digit is attainable. No hypothesis on larger cuts is used. -/
theorem coverage (v : ℕ → ℕ) (choice : Choice v) (n g : ℕ)
    (hg : 3 ≤ g)
    (low : ∀ j, 1 ≤ j → j < g → v j = j)
    (pairs : ∀ x y d, g ≤ x → x < y → y ≤ n → x+y=g+d →
      v x = 0 → v y = 0 → Can v n d) :
    ∀ t, t ≤ s v n → Can v n t := by
  have step : ∀ i, i < n → v (i+1) ≤ s v i + 1 := by
    intro i hi
    by_contra bad
    have c := choice (i+1)
    let d := s v i + 1
    have di : d ≤ i := by unfold d; omega
    have gd : g ≤ d := by
      by_contra h
      have t := initial v low d (by omega)
      have u := mono v di
      have a : s v i < d := by unfold d; omega
      nlinarith
    have cover : ∀ a b, g ≤ a → a < b → b ≤ d → a+b=g+d → v a ≠ 0 ∨ v b ≠ 0 := by
      intro a b ag ab bd eq
      by_cases x : v a = 0
      · right; intro y
        have q := pairs a b d ag ab (by omega) eq x y
        have w := truncate v choice q di
        unfold d at w
        omega
      · exact Or.inl x
    have w := paired v choice cover hg d g (by omega) gd (by omega) (by omega)
    have u := mono v di
    have h := initial v low (g-1) (by omega)
    have tri : 3*(g-1) ≤ 2*s v (g-1) := by
      rw [h]
      exact Nat.mul_le_mul_right (g-1) (show 3 ≤ g-1+1 by omega) |>.trans_eq (Nat.mul_comm _ _)
    have dd : d = s v i + 1 := rfl
    omega
  suffices a : ∀ k, k ≤ n → ∀ t, t ≤ s v k → Can v k t from a n (by omega)
  intro k
  induction k with
  | zero => simp [s, Can]
  | succ k ih =>
    intro le t ht
    rw [Can]
    rw [s] at ht
    by_cases h : t ≤ s v k
    · exact .inl (ih (by omega) t h)
    · have c := step k le
      exact .inr ⟨t-v (k+1),ih (by omega) _ (by omega),by omega⟩

/-- The lower bound on the fixed sum comes from 2r distinct labels at least g. -/
theorem cap (r g : ℤ) (hr : 3 ≤ r)
    (lower : 2*r*g+r*(2*r-1) ≤ r*(4*r+1)+g) : g ≤ r+1 := by
  by_contra h
  have a : r+2 ≤ g := by omega
  have b := mul_le_mul_of_nonneg_left a (show 0 ≤ 2*r-1 by omega)
  linarith

theorem binaryEight (g a b c d : ℤ) (one : a = 1)
    (x : 1 < b ∧ b ≤ a+1) (y : b < c ∧ c ≤ a+b+1) (z : c < d ∧ d ≤ a+b+c+1)
    (sum : a+b+c+d = 18-g) (cap8 : g ≤ 3) :
    g=3 ∧ b=2 ∧ c=4 ∧ d=8 := by
  omega

theorem move (g i j : ℤ) (a : 1 ≤ i) (b : i < j) (c : j ≤ 4) :
    g+i+j-5 = g ↔ ((i=1 ∧ j=4) ∨ (i=2 ∧ j=3)) := by
  omega

theorem onlyThree (g : ℤ) (low : 1 ≤ g) (high : g ≤ 3) :
    3 ∣ g ↔ g=3 := by omega

theorem nearestColumn (T g d : ℤ) :
    (T+g) + d - ((T-g)-d) = 2*(g+d) := by ring

theorem pathStep (g b : ℤ) (i : ℕ) :
    g * b^i + g * ((b-1)*b^i) = g * b^(i+1) := by
  rw [pow_succ]
  ring

end Golden.Gap

#print axioms Golden.Gap.mono
#print axioms Golden.Gap.size
#print axioms Golden.Gap.truncate
#print axioms Golden.Gap.initial
#print axioms Golden.Gap.paired
#print axioms Golden.Gap.coverage
#print axioms Golden.Gap.cap
#print axioms Golden.Gap.binaryEight
#print axioms Golden.Gap.move
#print axioms Golden.Gap.onlyThree
#print axioms Golden.Gap.nearestColumn
#print axioms Golden.Gap.pathStep
