import Golden.Lucas
import Golden.Compare
import Mathlib.Data.Set.Finite.Lattice

namespace Golden

def infinitePrimes (v : Seed) := {n | (term v n).Prime}.Infinite

def oddLucasIndices := {n : ℕ | Odd n ∧ (lucas n).Prime}

theorem lucas19 (n : ℕ) : 4 * term (2,1) n = lucas (6*n+9) := by
  have h : Rec (fun i => 4 * term (2,1) i) := by
    intro i
    change 4 * term (2,1) (i+2) + 4 * term (2,1) i = 18*(4*term (2,1) (i+1))
    rw [← Nat.mul_add, recurrence]
    ring
  exact congrFun (h.unique (lucas_rec 9) rfl rfl) n

theorem odd_lucas_iff :
    oddLucasIndices.Infinite ↔ infinitePrimes (1,1) ∨ infinitePrimes (3,1) := by
  constructor
  · intro h
    by_contra! he
    have bounded (v : Seed) (hv : ¬infinitePrimes v) :
        ∃ N, ∀ n > N, ¬ (term v n).Prime := by
      unfold infinitePrimes at hv
      rw [Set.infinite_iff_exists_gt] at hv
      push Not at hv
      obtain ⟨N,hN⟩ := hv
      exact ⟨N,fun n hn hp => (hN n hp).not_gt hn⟩
    obtain ⟨A,hA⟩ := bounded _ he.1
    obtain ⟨B,hB⟩ := bounded _ he.2
    obtain ⟨i,⟨hi,hp⟩,hbig⟩ := h.exists_gt (6*(A+B)+9)
    obtain ⟨j,hj⟩ := hi
    have cases : (∃ t > A, i = 6*t+5) ∨ (∃ t > B, i = 6*t+7) ∨ ∃ t, i = 6*t+9 := by
      by_cases a : i % 6 = 5
      · exact Or.inl ⟨(i-5)/6, by omega, by omega⟩
      by_cases b : i % 6 = 1
      · exact Or.inr (Or.inl ⟨(i-7)/6,by omega,by omega⟩)
      exact Or.inr (Or.inr ⟨(i-9)/6,by omega⟩)
    rcases cases with ⟨t,ht,hi⟩ | ⟨t,ht,hi⟩ | ⟨t,hi⟩
    · rw [hi, ← lucas11] at hp
      exact hA t ht hp
    · rw [hi, ← lucas29] at hp
      exact hB t ht hp
    · rw [hi, ← lucas19] at hp
      rcases hp.eq_one_or_self_of_dvd 4 (dvd_mul_right 4 _) with hl|hl
      · omega
      · have := large (2,1) (by decide) (by decide) t
        omega
  · intro h
    apply Set.infinite_of_forall_exists_gt
    intro n
    rcases h with h|h
    · obtain ⟨i,hp,hi⟩ := Set.Infinite.exists_gt h n
      refine ⟨6*i+5, ⟨⟨3*i+2,by omega⟩,?_⟩,by omega⟩
      rw [← lucas11]
      exact hp
    · obtain ⟨i,hp,hi⟩ := Set.Infinite.exists_gt h n
      refine ⟨6*i+7, ⟨⟨3*i+3,by omega⟩,?_⟩,by omega⟩
      rw [← lucas29]
      exact hp

end Golden
