import Mathlib.Algebra.BigOperators.Ring.Finset

/-! A nowhere-zero linear form has one nonzero coordinate on the prefix
reference. Values are residues represented by 0, 1 and 2. After normalizing
at the positive group the sum is 1 modulo three. Flipping a set adds the
sum on that set since -2 equals 1 modulo three. -/
namespace Golden.Reference
open Finset

def S (w : ℕ → ℕ) (k : ℕ) := ∑ i ∈ range k, w i

theorem step (w : ℕ → ℕ) (k : ℕ) : S w (k+1) = S w k + w k := by
  simp [S, sum_range_succ]

theorem bound {w : ℕ → ℕ} {d : ℕ}
    (single : ∀ i < d, w i < 3 ∧ (1+w i)%3 ≠ 0)
    (prefixes : ∀ k ≤ d, (1+S w k)%3 ≠ 0) :
    ∀ n ≤ d, S w n ≤ 1 := by
  intro n
  induction n with
  | zero => simp [S]
  | succ n ih =>
    intro hn
    have h := ih (by omega)
    have hs := single n hn
    have hp := prefixes (n+1) hn
    rw [step] at hp ⊢
    omega

theorem zero_coord {w : ℕ → ℕ} {n : ℕ} (h : S w n = 0) :
    ∀ i < n, w i = 0 := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [step] at h
    intro i hi
    by_cases hit : i = n
    · rw [hit]
      omega
    exact ih (by omega) i (by omega)

theorem unit_coord {w : ℕ → ℕ} {n : ℕ} (h : S w n = 1) :
    ∃ i < n, w i = 1 ∧ ∀ j < n, j ≠ i → w j = 0 := by
  induction n with
  | zero => simp [S] at h
  | succ n ih =>
    rw [step] at h
    by_cases z : S w n = 0
    · refine ⟨n, by omega, by omega, ?_⟩
      intro j hj hne
      exact zero_coord z j (by omega)
    obtain ⟨i, hi, hw, hu⟩ := ih (by omega)
    refine ⟨i, by omega, hw, ?_⟩
    intro j hj hne
    by_cases last : j = n
    · rw [last]
      omega
    exact hu j (by omega) hne

theorem axis {w : ℕ → ℕ} {d : ℕ}
    (total : S w d % 3 = 1)
    (single : ∀ i < d, w i < 3 ∧ (1+w i)%3 ≠ 0)
    (prefixes : ∀ k ≤ d, (1+S w k)%3 ≠ 0) :
    ∃ i < d, w i = 1 ∧ ∀ j < d, j ≠ i → w j = 0 := by
  have h := bound single prefixes d (le_refl d)
  exact unit_coord (by omega)

end Golden.Reference
#print axioms Golden.Reference.step
#print axioms Golden.Reference.bound
#print axioms Golden.Reference.zero_coord
#print axioms Golden.Reference.unit_coord
#print axioms Golden.Reference.axis
