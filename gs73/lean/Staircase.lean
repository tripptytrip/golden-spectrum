import Mathlib.LinearAlgebra.FiniteDimensional.Lemmas

/-! GS73. Every strict loss of columns witnesses one independent row,
over any field and with no coverage hypothesis. -/
namespace Golden.Staircase
open Module
variable {K V : Type*} [Field K] [AddCommGroup V] [Module K V] {n : ℕ}
variable (x : Fin n → V) (test : Fin n → V →ₗ[K] K)

theorem independent (diag : ∀ i, test i (x i) ≠ 0)
    (upper : ∀ i j, i < j → test j (x i) = 0) :
    LinearIndependent K x := by
  rw [Fintype.linearIndependent_iff]
  intro g hg i
  by_contra hi
  classical
  let s := Finset.univ.filter fun j => g j ≠ 0
  have hs : s.Nonempty := ⟨i, Finset.mem_filter.mpr ⟨Finset.mem_univ i, hi⟩⟩
  let m := s.max' hs
  have hm : g m ≠ 0 := (Finset.mem_filter.mp (s.max'_mem hs)).2
  have h := congrArg (test m) hg
  rw [map_sum, map_zero, Finset.sum_eq_single m] at h
  · rw [map_smul, smul_eq_mul] at h
    exact mul_ne_zero hm (diag m) h
  · intro j _ hj
    by_cases hzero : g j = 0
    · simp [hzero]
    have hjm : j ≤ m := Finset.le_max' s j
      (Finset.mem_filter.mpr ⟨Finset.mem_univ j, hzero⟩)
    rw [map_smul, upper j m (lt_of_le_of_ne hjm hj), smul_zero]
  · intro hn
    exact (hn (Finset.mem_univ _)).elim

theorem dimension_bound [Module.Finite K V] (diag : ∀ i, test i (x i) ≠ 0)
    (upper : ∀ i j, i < j → test j (x i) = 0) :
    n ≤ finrank K V := by
  simpa using (independent x test diag upper).fintype_card_le_finrank

#print axioms Golden.Staircase.independent
#print axioms Golden.Staircase.dimension_bound
end Golden.Staircase
