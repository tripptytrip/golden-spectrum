import Mathlib.Tactic.Ring
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Algebra.BigOperators.Group.Finset.Lemmas

/-! GS69. Local sign constraints and reconstruction on a chain of any length.
Coordinates are numbered 0,...,n. The chain includes n+1 pivot rows. -/
namespace Golden.Balanced
open Finset

def Sign (x : ℤ) : Prop := x = 1 ∨ x = -1
def Small (x : ℤ) : Prop := -1 ≤ x ∧ x ≤ 1

theorem exact_four (a b c d : ℤ) (ha : Sign a) (hb : Sign b)
    (hc : Sign c) (hd : Sign d) (h : 3 ∣ a+b+c-d) : a+b+c = d := by
  unfold Sign at *
  omega

theorem monotone_step (a b : ℤ)
    (h : Sign (1+b-a)) : b ≤ a := by
  unfold Sign at *
  omega

theorem unique_lift (a b : ℤ) (ha : Small a) (hb : Small b)
    (h : 3 ∣ a-b) : a = b := by
  unfold Small at *
  omega

def first (x : ℕ → ℤ) (n : ℕ) := (x 0 + x n) / 2
def diff (x : ℕ → ℤ) (j : ℕ) := (x (j+1) - x j) / 2
def partialSum (x : ℕ → ℤ) (i : ℕ) := ∑ j ∈ range i, diff x j

theorem first_small (x : ℕ → ℤ) (hx : ∀ j, Sign (x j)) (n : ℕ) :
    Small (first x n) ∧ 2 * first x n = x 0 + x n := by
  have h := hx 0
  have g := hx n
  unfold Sign at h g
  unfold first Small
  omega

theorem diff_small (x : ℕ → ℤ) (hx : ∀ j, Sign (x j)) (j : ℕ) :
    Small (diff x j) ∧ 2 * diff x j = x (j+1) - x j := by
  have h := hx j
  have g := hx (j+1)
  unfold Sign at h g
  unfold diff Small
  omega

theorem telescope (x : ℕ → ℤ) (hx : ∀ j, Sign (x j)) (i : ℕ) :
    2 * partialSum x i = x i - x 0 := by
  induction i with
  | zero => simp [partialSum]
  | succ i ih =>
    have h := (diff_small x hx i).2
    unfold partialSum at *
    rw [sum_range_succ]
    omega

/-- At coordinate i the first i differences enter positively, the rest negatively. -/
theorem reconstruct (x : ℕ → ℤ) (hx : ∀ j, Sign (x j)) (n i : ℕ) :
    first x n + partialSum x i - (partialSum x n - partialSum x i) = x i := by
  have a := (first_small x hx n).2
  have b := telescope x hx n
  have c := telescope x hx i
  omega

theorem disjoint_update (a b t : ℤ) (ht : Sign t)
    (h : (Sign a ∧ b = 0) ∨ (a = 0 ∧ Sign b)) : Sign (a-t*b) := by
  unfold Sign at *
  rcases ht with rfl | rfl <;> simp only [neg_mul, one_mul] <;> omega

theorem layer (j : ℕ) (q a k : ℤ) (h : 3^(j+1) ∣ q) (ha : a = 3^j + k*q) :
    3^j ∣ a ∧ ¬ 3^(j+1) ∣ a := by
  obtain ⟨u,hu⟩ := h
  rw [ha,hu,pow_succ]
  constructor
  · exact ⟨1+3*(k*u), by ring⟩
  · rintro ⟨v,hv⟩
    have he : (3:ℤ)^j * (1+3*(k*u)) = 3^j * (3*v) := by
      calc
        _ = 3^j + k*(3^j*3*u) := by ring
        _ = _ := hv.trans (by ring)
    have h0 : (3:ℤ)^j ≠ 0 := pow_ne_zero _ (by decide)
    have := mul_left_cancel₀ h0 he
    omega

end Golden.Balanced

#print axioms Golden.Balanced.exact_four
#print axioms Golden.Balanced.monotone_step
#print axioms Golden.Balanced.unique_lift
#print axioms Golden.Balanced.first_small
#print axioms Golden.Balanced.diff_small
#print axioms Golden.Balanced.telescope
#print axioms Golden.Balanced.reconstruct
#print axioms Golden.Balanced.disjoint_update
#print axioms Golden.Balanced.layer
