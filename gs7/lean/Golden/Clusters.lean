import Golden.Arithmetic
import Mathlib.Basic.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Data.Finset.Card
import Mathlib.Data.Fintype.Card
import Mathlib.Data.Set.Finite.Lattice

/-! GS6's finite deduction and quantifiers. The one-position analytic estimates
are EXPLICIT HYPOTHESES. This module does not prove the distribution theorem. -/
namespace Golden

def hits (v : Seed) (J : Finset ℕ) : Finset ℕ :=
  J.filter fun n => Nat.Prime (term v n)

def score (v : Seed) (n : ℕ) : ℝ := if Nat.Prime (term v n) then 1 else 0

theorem score_eq (v : Seed) (J : Finset ℕ) :
    ∑ n ∈ J, score v n = ((hits v J).card : ℝ) :=
  Finset.sum_boole (fun n => Nat.Prime (term v n)) J

theorem weighted_count (S : Finset Seed) (J : Finset ℕ) (w : Seed → ℝ) :
    ∑ n ∈ J, ∑ v ∈ S, w v * score v n =
    ∑ v ∈ S, w v * ((hits v J).card : ℝ) := by
  rw [Finset.sum_comm]
  exact Finset.sum_congr rfl fun v _ => by rw [← Finset.mul_sum, score_eq]

/-- Analytic targets stated in terms of *one* prime at a time. In GS6's
normalization S₀ is at most the product bound k b A (plus 1% slack), and
each prime sum is at least 0.95 A / 21. The choice of k ensures 23 b (m-1) ≤ 1. -/
def SingleEstimates (m : ℕ) (J : Finset ℕ) : Prop :=
  ∀ B : ℕ, ∃ (S : Finset Seed) (w : Seed → ℝ) (A b : ℝ),
    0 < A ∧ 0 < b ∧ 23 * b * ((m : ℝ)-1) ≤ 1 ∧
    (∀ v ∈ S, 0 < v.1 ∧ v.1 < v.2 ∧ B < label v ∧ 0 ≤ w v) ∧
    (∑ v ∈ S, w v) ≤ (101/100 : ℝ) * J.card * b * A ∧
    (∀ n ∈ J, 95/100 * A ≤ 21 * ∑ v ∈ S, w v * score v n)

theorem weighted_selection (m : ℕ) (hm : 2 ≤ m) (J : Finset ℕ) (hj : J.Nonempty)
    (S : Finset Seed) (w : Seed → ℝ) (A b : ℝ)
    (ha : 0 < A) (_hb : 0 < b) (hcap : 23 * b * ((m : ℝ)-1) ≤ 1)
    (hw : ∀ v ∈ S, 0 ≤ w v)
    (mass : (∑ v ∈ S, w v) ≤ (101/100 : ℝ) * J.card * b * A)
    (one : ∀ n ∈ J, 95/100 * A ≤ 21 * ∑ v ∈ S, w v * score v n) :
    ∃ v ∈ S, m ≤ (hits v J).card := by
  by_contra! h
  have hh := Finset.sum_le_sum one
  rw [Finset.sum_const, nsmul_eq_mul, ← Finset.mul_sum, weighted_count] at hh
  have hu : (∑ v ∈ S, w v * ((hits v J).card : ℝ)) ≤
      (∑ v ∈ S, w v) * ((m : ℝ)-1) := by
    rw [Finset.sum_mul]
    apply Finset.sum_le_sum
    intro v hv
    apply mul_le_mul_of_nonneg_left _ (hw v hv)
    have aux : ((hits v J).card : ℝ) + 1 ≤ (m : ℝ) := by exact_mod_cast h v hv
    linarith
  have hm' : 2 ≤ (m : ℝ) := by exact_mod_cast hm
  have hv := mul_le_mul_of_nonneg_right mass (show 0 ≤ (m : ℝ)-1 by linarith)
  have hk : 0 < (J.card : ℝ) := by exact_mod_cast Finset.card_pos.mpr hj
  have hak := mul_pos hk ha
  have hlast := mul_le_mul_of_nonneg_left hcap hak.le
  linarith only [hlast,hv,hu,hh,hak]

def labelsWith (m : ℕ) (J : Finset ℕ) : Set ℕ :=
  {M | ∃ v : Seed, start v ∧ label v = M ∧ m ≤ (hits v J).card}

theorem clusters_of_estimates (m : ℕ) (hm : 2 ≤ m) (J : Finset ℕ)
    (hj : J.Nonempty) (h : SingleEstimates m J) : (labelsWith m J).Infinite := by
  apply Set.infinite_of_forall_exists_gt
  intro B
  obtain ⟨S,w,A,b,ha,hb,hcap,hw,mass,one⟩ := h B
  obtain ⟨v,hv,hcount⟩ := weighted_selection m hm J hj S w A b ha hb hcap
    (fun x hx => (hw x hx).2.2.2) mass one
  obtain ⟨ht,htr,hM,_⟩ := hw v hv
  obtain ⟨n,hn⟩ := Finset.card_pos.mp (show 0 < (hits v J).card by omega)
  have hp := (Finset.mem_filter.mp hn).2
  have hv' := prime_forces_start v ht (ht.trans htr) (Or.inl (by omega)) n hp
  exact ⟨label v,⟨v,hv',rfl,hcount⟩,hM⟩

def pairLabels (i j : ℕ) : Set ℕ :=
  {M | ∃ v : Seed, start v ∧ label v = M ∧ i ≠ j ∧
    Nat.Prime (term v i) ∧ Nat.Prime (term v j)}

theorem recurring_pair (J : Finset ℕ) (h : (labelsWith 2 J).Infinite) :
    ∃ i ∈ J, ∃ j ∈ J, i ≠ j ∧ (pairLabels i j).Infinite := by
  classical
  by_contra bad
  have hf : ∀ i ∈ J, ∀ j ∈ J, (pairLabels i j).Finite := by
    intro i hi j hj
    by_cases he : i = j
    · have h0 : pairLabels i j = ∅ := by
        ext M
        simp [pairLabels,he]
      rw [h0]
      exact Set.finite_empty
    · by_contra hh
      exact bad ⟨i,hi,j,hj,he,hh⟩
  apply h
  refine (J.finite_toSet.biUnion (fun i hi =>
    J.finite_toSet.biUnion (fun j hj => hf i hi j hj))).subset ?_
  rintro M ⟨v,hv,hM,hc⟩
  obtain ⟨i,hi,j,hj,ne⟩ := Finset.one_lt_card.mp hc
  obtain ⟨hi,pi⟩ := Finset.mem_filter.mp hi
  obtain ⟨hj,pj⟩ := Finset.mem_filter.mp hj
  exact Set.mem_biUnion hi (Set.mem_biUnion hj ⟨v,hv,hM,ne,pi,pj⟩)

theorem two_of_estimates (J : Finset ℕ) (hj : J.Nonempty) (h : SingleEstimates 2 J) :
    ∃ i ∈ J, ∃ j ∈ J, i ≠ j ∧ (pairLabels i j).Infinite :=
  recurring_pair J (clusters_of_estimates 2 le_rfl J hj h)

end Golden
