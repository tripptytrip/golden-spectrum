import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Data.ZMod.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.NormNum

/-! GS12. Inclusion-exclusion, the subset obstruction, and general bounds. -/
namespace Golden.Overlaps

variable {I : Type}

theorem exclusive [DecidableEq I] (hit : I → Prop) [DecidablePred hit] (s : Finset I) :
    (if ∀ i ∈ s, ¬hit i then (1:ℤ) else 0) =
      ∑ t ∈ s.powerset, (-1:ℤ)^t.card * ∏ i ∈ t, if hit i then (1:ℤ) else 0 := by
  have h := Finset.prod_sub (fun _ : I => (1:ℤ)) (fun i => if hit i then (1:ℤ) else 0) s
  simp only [Finset.prod_const_one,mul_one] at h
  rw [← h]
  split
  next hn => exact (Finset.prod_eq_one (fun i hi => by simp [hn i hi])).symm
  next hn =>
    push Not at hn
    obtain ⟨i,hi,hh⟩ := hn
    exact (Finset.prod_eq_zero (i:=i) hi (by simp [hh])).symm

/-- Flipping a subset preserves the target congruence iff twice its sum vanishes. -/
theorem flip {m z : ℤ} (hz : m ∣ z) (s : Finset I) (x : I → ℤ) :
    m ∣ z - 2 * ∑ i ∈ s, x i ↔ m ∣ 2 * ∑ i ∈ s, x i := by
  rw [sub_eq_add_neg,Int.dvd_add_right hz,dvd_neg]

theorem even_mod (l z : ℤ) : 2*l ∣ 2*z ↔ l ∣ z :=
  Int.mul_dvd_mul_iff_left (by decide)

theorem odd_mod {l : ℤ} (hl : Odd l) (z : ℤ) : l ∣ 2*z ↔ l ∣ z := by
  constructor
  · obtain ⟨k,hk⟩ := hl
    intro h
    have hz : z = l*z - k*(2*z) := by rw [hk]; ring
    nth_rw 1 [hz]
    exact dvd_sub (dvd_mul_right _ _) (dvd_mul_of_dvd_right h k)
  · exact fun h => dvd_mul_of_dvd_right h 2

/-- The r-1 free signs give r distinct prefix sums. -/
theorem capacity {m n : ℕ} [NeZero m] (z : ℕ → ZMod m)
    (good : ∀ s ⊆ Finset.range n, s.Nonempty → ∑ j ∈ s, z j ≠ 0) :
    n+1 ≤ m := by
  let f (i : Fin (n+1)) := ∑ j ∈ Finset.range i.val, z j
  have sep (i j : Fin (n+1)) (h : i.val < j.val) : f i ≠ f j := by
    intro e
    have a := Finset.sum_sdiff (f:=z) (Finset.range_mono h.le)
    change _ + f i = f j at a
    rw [e] at a
    refine good (Finset.range j.val \ Finset.range i.val)
      (Finset.Subset.trans Finset.sdiff_subset (Finset.range_mono (by omega))) ?_ ?_
    · exact ⟨i.val,Finset.mem_sdiff.mpr ⟨Finset.mem_range.mpr h,by simp⟩⟩
    · exact add_right_cancel (a.trans (zero_add _).symm)
  have inj : Function.Injective f := by
    intro i j e
    rcases lt_trichotomy i.val j.val with h|h|h
    · exact (sep i j h e).elim
    · exact Fin.ext h
    · exact (sep j i h e.symm).elim
  simpa only [Fintype.card_fin,ZMod.card] using Fintype.card_le_of_injective f inj

theorem ternary_cutoff {n : ℕ} (z : ℕ → ZMod 3)
    (good : ∀ s ⊆ Finset.range n, s.Nonempty → ∑ j ∈ s, z j ≠ 0) :
    n+1 ≤ 3 := capacity z good

theorem rank_factor {q u : ℝ} (hq : 5 ≤ q) (hu : q ≤ u) :
    1 - q*(u-1)/((q-1)*(q^2*u-1)) =
    1 - 1/(q*(q-1)) + (q+1)/(q*(q^2*u-1)) := by
  have h : 0 < q := by linarith
  have k : 0 < q-1 := by linarith
  have j : 0 < q^2*u-1 := by
    have : (5:ℝ)^2*5 ≤ q^2*u := by gcongr; linarith
    linarith
  field_simp
  ring

end Golden.Overlaps
