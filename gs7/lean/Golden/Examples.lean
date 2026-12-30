import Golden.Clusters
import Mathlib.Tactic.NormNum.Prime

namespace Golden

theorem five_primes_59 : 5 ≤ (hits (3,2) (Finset.range 6)).card := by
  have h₀ : Nat.Prime (term (3,2) 0) := by change Nat.Prime 59; norm_num
  have h₁ : Nat.Prime (term (3,2) 1) := by change Nat.Prime 1061; norm_num
  have h₃ : Nat.Prime (term (3,2) 3) := by change Nat.Prime 341641; norm_num
  have h₄ : Nat.Prime (term (3,2) 4) := by change Nat.Prime 6130499; norm_num
  have h₅ : Nat.Prime (term (3,2) 5) := by change Nat.Prime 110007341; norm_num
  have sub : ({0,1,3,4,5} : Finset ℕ) ⊆ hits (3,2) (Finset.range 6) := by
    intro i hi
    simp only [Finset.mem_insert, Finset.mem_singleton] at hi
    rw [hits, Finset.mem_filter, Finset.mem_range]
    rcases hi with rfl | rfl | rfl | rfl | rfl <;> exact ⟨by decide, by assumption⟩
  exact le_trans (by decide) (Finset.card_le_card sub)

end Golden
